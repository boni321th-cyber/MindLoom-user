# PR0 Static Parser Source-Span Semantics, Unicode Columns and Raw Blob Mapping — Batch 272

**Document ID:** MINDLOOM-ARCH-277  
**Research batch:** 272  
**Status:** IN_RESEARCH / DRAFT — source-span specification; no parser or tests created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 253, 271, 275 and 276

---

## 1. Executive result

Python AST source columns are **UTF-8 byte offsets**, not Unicode character indexes. Python tokenize positions use Unicode code-point columns. Mixing these coordinate systems causes wrong source excerpts whenever non-ASCII text appears before a declaration — including Bangla, accented characters, CJK or emoji.

The PR0 parser must therefore:
- parse only strict UTF-8 source bytes;
- preserve raw Git blob bytes and line endings;
- map AST byte columns to absolute raw-byte offsets;
- store byte columns and display/code-point columns separately;
- use end-exclusive spans;
- never slice a Python string directly with AST byte offsets;
- retain exact source blob SHA and raw SHA-256;
- represent missing end positions as incomplete rather than inventing them.

The canonical source locator is the raw Git blob + AST node type + exact byte span + extractor identity. Human-readable line/column coordinates are navigation metadata, not the primary cryptographic identity.

## 2. Python AST and tokenizer coordinate semantics

The official Python AST documentation states:
- lineno/end_lineno are 1-based source line numbers;
- col_offset/end_col_offset are UTF-8 byte offsets;
- end offsets are after the final symbol;
- end positions may be absent.

The official tokenize documentation uses Unicode code-point columns for TokenInfo.start/end, with a tab counting as one column rather than expanding to a tab stop.

Therefore AST and tokenize columns are not interchangeable.

### 2.1 Coordinate systems

| Coordinate | Meaning | Use |
|---|---|---|
| line_1based | Physical source line, 1-based | Human navigation |
| ast_col_utf8_bytes | AST column offset measured in UTF-8 bytes | Exact AST span mapping |
| token_col_codepoints | Tokenizer column measured in Unicode code points | Cross-check/debug only |
| display_col_visual | Optional visual column after tab expansion | UI display only; never identity |
| absolute_blob_byte_offset | Offset into raw Git blob bytes | Exact source slicing/hash |
| span_end_exclusive | End boundary after final token | Exact span semantics |

Never label AST col_offset as a character column.

## 3. Raw source decoding policy

- Read exact Git blob bytes from the Git object database.
- Compute raw SHA-256 before decoding.
- Accept UTF-8 only; no implicit locale encoding.
- Reject invalid UTF-8.
- Reject UTF-8 BOM for PR0 source inputs unless a future explicit source-format decision adds BOM offset handling.
- If an encoding cookie exists, it must declare UTF-8 or a recognized UTF-8 spelling; reject other encodings.
- Do not normalize Unicode.
- Do not normalize line endings before computing hashes or source spans.
- Record detected line-ending styles (LF, CRLF, CR, mixed) in the file manifest.
- A file with mixed line endings may be parsed if the Python parser accepts it, but the raw bytes and exact line boundaries must be preserved. If span mapping cannot be proven, mark the file partial.
- Do not use universal-newline text I/O as the source of truth; it can transform CRLF/CR into LF.

The parser may decode the raw bytes to a Python str for ast.parse, but the raw bytes remain the source of truth for offsets and snippets.

## 4. Raw byte line map

Build a deterministic line map directly from raw bytes:
- scan byte-by-byte;
- recognize LF, CRLF and CR line terminators;
- record each physical line's raw byte start;
- record content-end offset excluding the line terminator;
- record terminator type and byte length;
- preserve the final unterminated line;
- do not use bytes.splitlines() as an unexamined shortcut because it recognizes additional separators beyond the Python source newline policy.

For an AST node:
- validate lineno/end_lineno exist and are within line count;
- validate col_offset/end_col_offset are non-negative;
- convert each AST UTF-8 byte column to an absolute raw blob offset using the line's raw byte start;
- reject a column that points beyond the line content bytes;
- for a multi-line node, slice from start absolute byte offset through end absolute byte offset;
- decode the selected raw span as UTF-8 strictly;
- compute SHA-256 over the exact raw span bytes.

This mapping must be tested against ast.get_source_segment on a fixture corpus, but the raw-byte mapper remains authoritative for cryptographic source evidence.

## 5. Multi-byte Unicode and Bangla handling

A source line can contain fewer Unicode code points than UTF-8 bytes. Example:
- Bangla character ক is three UTF-8 bytes;
- ASCII character A is one UTF-8 byte;
- an emoji such as 😀 is four UTF-8 bytes.

If an AST node begins after a Bangla string/comment, its AST col_offset is greater than its Python character column. Slicing decoded source by the AST byte offset will point to the wrong character.

Required fixtures:
1. ASCII prefix before AST node.
2. Bangla text in a comment before a node on the same line.
3. Bangla string literal before a later expression.
4. emoji in a string/comment before a node.
5. combining character sequence.
6. NFC and NFD visually equivalent text; preserve distinct code points.
7. multi-byte Unicode in dictionary keys used by parser fixtures.
8. tabs before node; no visual expansion in canonical column.
9. Unicode on a previous line; verify line start offsets.
10. Unicode inside a multi-line declaration.

Expected behavior:
- AST byte offsets map to the exact source bytes.
- code-point columns are computed separately for display.
- no normalization or visual-column conversion changes source identity.
- report stores UTF-8 byte coordinates as primary.

## 6. Line endings and absolute offsets

### 6.1 LF
Each LF terminates one physical line. The next line's raw byte start is previous line end + 1.

### 6.2 CRLF
CRLF is a two-byte terminator. The next line's raw byte start advances by two bytes. AST columns refer to the line's content, not the CRLF terminator.

### 6.3 CR-only
If the Python parser recognizes CR-only line endings, the line map must preserve CR as one-byte terminator. Otherwise the source is rejected as unsupported. This behavior must be verified under the pinned Python minor version.

### 6.4 Mixed endings
Preserve and record the exact per-line terminator sequence. Do not convert the file to a uniform newline style before AST parsing or hashing.

### 6.5 Final line without terminator
The final line is valid if Python accepts the source. Its content-end is raw EOF.

## 7. Source span data contract

Each source evidence entry should include:

| Field | Type | Meaning |
|---|---|---|
| repository_path | string | Normalized repository-relative POSIX path |
| commit_sha | string | Full source commit |
| tree_sha | string | Exact source tree |
| git_mode | string | 100644 or explicitly allowed 100755 |
| git_blob_sha | string | Git object identity |
| raw_sha256 | string | SHA-256 of exact blob bytes |
| byte_length | integer | Exact blob byte count |
| extractor_id | string | Extractor responsible for this record |
| node_type | string | AST node class |
| start_line | integer | 1-based line |
| start_col_utf8_bytes | integer | AST byte column |
| end_line | integer/null | 1-based line, null if AST omits it |
| end_col_utf8_bytes | integer/null | AST byte column, null if omitted |
| start_byte_offset | integer | Absolute offset into raw blob |
| end_byte_offset | integer/null | Exclusive absolute offset |
| span_sha256 | string/null | Hash of exact source span bytes |
| span_status | enum | EXACT, START_ONLY, UNAVAILABLE, INVALID |
| line_ending_style | enum | LF, CRLF, CR, MIXED, NONE |
| source_excerpt | string/null | Optional bounded excerpt; never identity |

### 7.1 Missing AST end positions

- Do not synthesize end_lineno/end_col_offset from a guessed AST child.
- If the extractor can prove an exact end from a separately recognized token pattern, store a second provenance method and distinguish it from AST end positions.
- Otherwise set span_status=START_ONLY and mark source evidence partial.
- A required record that needs exact source span cannot be COMPLETE if its span is START_ONLY.

## 8. Multi-source provenance

Some records derive from more than one source location.

### Inherited capability expansion
Store separate spans:
- base class capability declaration;
- GlobalCore subject factory mapping;
- subject engine inheritance/constructor mapping.

The relationship record binds those source entries. Do not synthesize one continuous span across files.

### Shared discipline registration
Store separate spans:
- subject engine call to register_discipline_capabilities;
- shared helper's subject-to-registration tuple;
- shared handler function definition.

The shared handler may serve several subjects; each subject-qualified registration remains a distinct record with the same handler-definition provenance.

### Router and validator parity
Store:
- router map entry span;
- validator allowlist/branch span;
- canonical capability declaration span.

### Test reference
Store:
- literal test-case tuple or function-call span;
- source declaration span;
- whether the parser proves an actual execution call, only a string/name reference, or a generated test template.

## 9. Stable source locator and record identity

Proposed source locator ID:

[
L = SHA256(
	exttt{"MINDLOOM-SOURCE-LOCATOR-v1\0"} ; || ; JCS(locator_payload)
)
]

Locator payload:
- source commit SHA;
- normalized repository path;
- raw source SHA-256;
- extractor ID;
- AST node type;
- start/end byte offsets;
- semantic key.

A record may have multiple locator IDs. Its record ID is derived from record kind, qualified semantic identity and the ordered locator IDs. Any source edit that changes file bytes or span creates a new locator, even if the semantic capability name remains unchanged.

This avoids treating a bare line number as durable identity.

## 10. Source excerpt safety

- Source excerpt is optional and is never used as the identity source.
- Maximum excerpt bytes are bounded by the report schema.
- Excerpts are decoded from the exact raw span bytes.
- Escape control characters when shown in logs.
- Do not include entire source files.
- Secret-pattern scan the final report before artifact publication.
- Prefer storing span hashes and line/byte coordinates over storing source text.

## 11. Source-span acceptance matrix

| Fixture | Expected result |
|---|---|
| ASCII source | exact AST/raw-byte span |
| Bangla before AST node | byte offset differs from code-point column; exact span |
| Emoji before AST node | four-byte UTF-8 mapping exact |
| Combining sequence | preserve exact code points |
| Tab before node | AST byte column exact; visual column separate |
| LF file | exact mapping |
| CRLF file | exact mapping with two-byte line terminator |
| CR-only file | pinned-runtime verified or reject |
| Mixed line endings | exact per-line map or PARTIAL |
| No final newline | exact mapping to EOF |
| UTF-8 BOM | reject under current policy |
| Latin-1 encoding cookie | reject |
| Non-UTF8 byte sequence | reject |
| Missing end position | START_ONLY, not fabricated |
| Multi-line AST node | correct start/end absolute offsets |
| AST col beyond content bytes | invalid span finding |
| Wrong raw blob hash | source-integrity failure |

## 12. New finding codes

- SRC026 — unsupported source encoding cookie.
- SRC027 — UTF-8 BOM not permitted by current source policy.
- SRC028 — invalid line-ending/source line map.
- SRC029 — AST UTF-8 byte column outside raw line content.
- SRC030 — AST end position missing for required exact-span record.
- SRC031 — raw span digest mismatch.
- SRC032 — source snippet decode failure.
- SRC033 — AST/tokenizer coordinate systems were mixed.
- SRC034 — source span cannot be reproduced from pinned blob bytes.

## 13. Implementation acceptance requirements

- [ ] Pin Python minor version for the canonical parser run.
- [ ] Use AST byte columns as byte offsets, not string indexes.
- [ ] Build line offsets from raw blob bytes.
- [ ] Preserve CRLF/LF and record line-ending style.
- [ ] Test Bangla, emoji, combining characters and tabs.
- [ ] Compare selected spans against ast.get_source_segment and tokenize-derived coordinate conversions.
- [ ] Verify multi-line and inherited/shared multi-file provenance.
- [ ] Verify span SHA-256 in a fresh process.
- [ ] Ensure source_excerpt never enters the record identity.
- [ ] Ensure no AST source span is synthesized when AST positions are missing.

## 14. References

- Python AST documentation: https://docs.python.org/3/library/ast.html — AST col_offset/end_col_offset are UTF-8 byte offsets; end positions may be absent.
- Python tokenize documentation: https://docs.python.org/3/library/tokenize.html — token columns count Unicode code points; tabs count as one column.
- Python 3.12 AST documentation: https://docs.python.org/3.12/library/ast.html — verify semantics against MindLoom's audited Python 3.12 CI environment.

## 15. Next batch

**Batch 273 — PR0 Parser Runtime Version Pin, AST Grammar Compatibility and Cross-Version Reproducibility.**

- Compare Python 3.12 and 3.13 AST behavior for the exact extractor grammar.
- Define grammar_version and Python runtime compatibility policy.
- Identify syntax changes relevant to f-strings, type parameters and new AST nodes.
- Specify version-upgrade golden tests and report invalidation rules.
- Documentation-only; no parser, tests, dependency or CI changes.
