"""Live, sequential lesson benchmark across 25 subject contexts using the shared lesson generator.

Run with GROQ_API_KEY set:
    python -m tests.subject_topic_benchmark --output subject-topic-benchmark.json

The prompts are ephemeral test inputs only. They are never ingested into knowledge,
saved as lessons, or registered as engine capabilities. The ten original subject
contexts receive ten core prompts each; the fifteen additional contexts receive
six core prompts each. Every subject also receives one Bengali notation/number/unit
stress prompt, for 215 requests total. The JSON report preserves every response
for human review.
"""
from __future__ import annotations

import argparse
import json
import os
import time
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.ai_engine import AIEngine
from src.engines.global_core import GlobalCore
from benchmark_checkpoint import atomic_write_json, case_id, load_checkpoint, reusable_cases
from src.ai_provider_policy import model_token_budgets

TOPIC_CASES = {
    "biology": [
        "Explain how membrane structure controls selective transport, comparing diffusion, facilitated diffusion and active transport.",
        "Trace how genetic information becomes a functional protein, including transcription, translation and regulation.",
        "Compare innate and adaptive immunity and explain how their components coordinate during infection.",
        "Explain how natural selection changes allele frequencies and distinguish it from genetic drift.",
        "Analyze how cellular respiration couples oxidation-reduction reactions to ATP production.",
        "Compare the roles of DNA replication, repair and recombination in genome stability and variation.",
        "Explain how feedback loops maintain homeostasis, using endocrine regulation as an example.",
        "Analyze the ecological consequences of removing a keystone species from a food web.",
        "Compare mitosis and meiosis by purpose, chromosome behaviour and genetic outcome.",
        "Explain how experimental controls and sample size affect the strength of a biological conclusion.",
    ],
    "chemistry": [
        "Explain how molecular geometry and electron-pair repulsion determine bond angles, including limitations of the simple model.",
        "Compare ionic, covalent and metallic bonding in terms of electron behaviour and resulting properties.",
        "Explain how equilibrium responds to changes in concentration, pressure and temperature, and distinguish kinetics from equilibrium.",
        "Analyze the relationship between intermolecular forces, boiling point and vapour pressure.",
        "Explain oxidation and reduction using electron transfer and oxidation states, then identify both processes in a reaction.",
        "Compare strong and weak acids using dissociation, concentration and pH without confusing strength with amount.",
        "Explain how reaction mechanisms and activation energy affect reaction rate and catalyst action.",
        "Analyze periodic trends using effective nuclear charge, shielding and atomic structure.",
        "Explain why solubility depends on both enthalpy and entropy, not only a memorized rule.",
        "Describe how spectroscopy can be used to infer molecular structure and state what the evidence cannot establish alone.",
    ],
    "physics": [
        "Derive the work-energy theorem and explain when mechanical energy is conserved.",
        "Compare inertial and non-inertial reference frames and explain the role of fictitious forces.",
        "Explain how electric fields and electric potential are related but physically distinct.",
        "Analyze a damped oscillator and compare underdamped, critically damped and overdamped motion.",
        "Explain conservation of momentum in collisions and distinguish elastic from inelastic collisions.",
        "Describe how wave superposition produces interference and explain the conditions for stable patterns.",
        "Explain the microscopic basis of resistance and how temperature can change conductivity.",
        "Compare heat, internal energy and temperature using a thermodynamic system.",
        "Explain why orbital motion is continuous free fall and relate gravitational force to centripetal acceleration.",
        "Discuss the assumptions and limits of the ideal gas model when predicting real-gas behaviour.",
    ],
    "mathematics": [
        "Explain why a continuous function on a closed bounded interval attains a maximum and minimum.",
        "Compare algebraic, geometric and numerical approaches to solving a nonlinear equation.",
        "Derive the chain rule from the limit definition and interpret it as composition of rates.",
        "Explain linear independence, span and basis, and how these ideas determine dimension.",
        "Analyze convergence of an infinite series and distinguish necessary from sufficient tests.",
        "Explain eigenvalues and eigenvectors geometrically and connect them to linear transformations.",
        "Compare conditional probability, independence and mutually exclusive events.",
        "Explain the role of assumptions in a proof by induction and show why the base case matters.",
        "Discuss numerical error, conditioning and stability when solving a system of equations.",
        "Explain how integration can represent accumulated change and compare definite and indefinite integrals.",
    ],
    "geography": [
        "Explain how atmospheric circulation, ocean currents and landforms interact to shape regional climate.",
        "Compare weather and climate and discuss how observations across different time scales are used.",
        "Analyze how urban heat islands form and evaluate planning strategies that can reduce their intensity.",
        "Explain the physical processes behind river meanders, floodplains and delta formation.",
        "Compare demographic transition, migration and urbanization as drivers of population change.",
        "Explain how plate boundaries produce different tectonic hazards and why risk varies by location.",
        "Analyze how remote sensing and GIS complement field surveys while introducing uncertainty.",
        "Explain the links between soil formation, vegetation, topography and land-use change.",
        "Compare absolute and relative location and explain why map projections distort spatial properties.",
        "Evaluate how watershed characteristics influence flood response and water-resource planning.",
    ],
    "ict": [
        "Explain how an operating system manages processes, memory and device access, including trade-offs.",
        "Compare recursion and iteration in terms of correctness, memory use and computational complexity.",
        "Explain how public-key cryptography enables secure communication and why key management matters.",
        "Analyze how database normalization reduces anomalies and when denormalization may be justified.",
        "Explain how network routing, addressing and transport protocols work together to deliver data.",
        "Compare time and space complexity and explain why asymptotic notation does not predict every runtime.",
        "Explain how race conditions arise in concurrent programs and compare common prevention strategies.",
        "Describe the software development lifecycle and how testing strategies reduce different classes of defects.",
        "Explain how error detection differs from error correction in digital communication.",
        "Analyze privacy and security risks in an AI-enabled application and propose layered mitigations.",
    ],
    "statistics": [
        "Compare sampling bias, measurement error and random sampling variation, with implications for inference.",
        "Explain the central limit theorem and clarify what it does and does not say about raw data.",
        "Compare confidence intervals and prediction intervals and interpret their uncertainty correctly.",
        "Explain p-values, significance levels and effect sizes without treating them as interchangeable.",
        "Analyze how confounding can distort an observed association and how study design can address it.",
        "Compare linear regression assumptions and diagnose what residual patterns may indicate.",
        "Explain Bayesian updating and how prior information combines with observed evidence.",
        "Discuss multiple testing and why unadjusted repeated hypothesis tests inflate false-positive risk.",
        "Compare mean, median and robust estimators when distributions contain outliers.",
        "Explain statistical power and how sample size, variability and effect size influence it.",
    ],
    "economics": [
        "Explain how price elasticity, income and cross-price elasticity describe different market responses.",
        "Compare monetary and fiscal policy transmission channels and their time lags.",
        "Analyze how a binding price ceiling changes shortages, allocation and non-price costs.",
        "Explain comparative advantage and why trade can benefit parties with different productivity levels.",
        "Compare market failure from externalities, public goods and asymmetric information.",
        "Explain the relationship between inflation, nominal interest rates and real purchasing power.",
        "Analyze how market structure affects pricing, output and incentives for innovation.",
        "Compare GDP, real GDP per capita and broader measures of welfare, including their limitations.",
        "Explain how unemployment is measured and distinguish frictional, structural and cyclical unemployment.",
        "Analyze how exchange-rate changes can affect import prices, exports and domestic inflation.",
    ],
    "bangla": [
        "বাংলা ভাষার ধ্বনি, বর্ণ ও উচ্চারণের পার্থক্য উদাহরণসহ বিশ্লেষণ করো এবং ধ্বনিতত্ত্বের সীমা ব্যাখ্যা করো।",
        "বাংলা বাক্যে কারক ও বিভক্তির সম্পর্ক বিশ্লেষণ করো; একই বিভক্তি ভিন্ন কারকে কীভাবে ব্যবহৃত হয় দেখাও।",
        "বাংলা সাহিত্যে রূপক, উপমা ও উৎপ্রেক্ষার কার্যগত পার্থক্য উদাহরণসহ ব্যাখ্যা করো।",
        "বাংলা গদ্যের সাধু ও চলিত রীতির ঐতিহাসিক বিকাশ এবং আধুনিক ব্যবহারের পার্থক্য আলোচনা করো।",
        "একটি কবিতার ছন্দ, মাত্রা, যতি ও অন্ত্যমিল বিশ্লেষণের পদ্ধতি ব্যাখ্যা করো।",
        "বাংলা শব্দগঠনে উপসর্গ, প্রত্যয়, সমাস ও সন্ধির পার্থক্য উদাহরণসহ দেখাও।",
        "বাংলা সাহিত্যের কোনো রচনার বর্ণনাকারী, দৃষ্টিকোণ ও চরিত্র-নির্মাণ বিশ্লেষণ করার কাঠামো দাও।",
        "বাংলা ভাষায় প্রমিত বানান নির্ধারণে ধ্বনি, ব্যুৎপত্তি ও প্রচলনের ভূমিকা তুলনা করো।",
        "বাংলা অনুচ্ছেদের যুক্তির ধারাবাহিকতা, সংযোগ ও বিষয়বাক্য মূল্যায়নের মানদণ্ড ব্যাখ্যা করো।",
        "বাংলা অনুবাদে অর্থ, রেজিস্টার, সাংস্কৃতিক ইঙ্গিত ও বাক্যগঠনের ভারসাম্য কীভাবে রাখা যায় বিশ্লেষণ করো।",
    ],
    "english": [
        "Compare restrictive and non-restrictive relative clauses and explain how punctuation changes meaning.",
        "Analyze how tense, aspect and modality interact in English to express time, completion and speaker stance.",
        "Explain the difference between cohesion and coherence and evaluate how reference and substitution support a text.",
        "Compare metaphor, metonymy and synecdoche, including cases where interpretation depends on context.",
        "Explain how information structure and word order affect emphasis in English sentences.",
        "Analyze the difference between a phoneme, allophone and minimal pair with clear diagnostic reasoning.",
        "Compare reported speech and free indirect discourse in narrative writing.",
        "Explain how modal verbs express epistemic and deontic meanings and why context matters.",
        "Evaluate an argumentative paragraph for claim, evidence, warrant, counterargument and logical fallacies.",
        "Discuss translation choices involving idiom, register, ambiguity and culturally specific meaning.",
    ],
}


# Ephemeral evaluation prompts only: never ingested as curriculum or learner knowledge.
ADDITIONAL_SUBJECT_CASES = {
    "astronomy": [
        "Explain stellar evolution as a function of stellar mass.",
        "Compare apparent and absolute magnitude and explain distance effects.",
        "Explain Kepler's laws and orbital motion.",
        "Compare stellar parallax, standard candles and redshift as distance indicators, including their uncertainty.",
        "Explain the evidence for exoplanets from transit and radial-velocity observations.",
        "Analyze how spectral lines reveal stellar temperature, composition and motion.",
    ],
    "electronics": [
        "Explain Kirchhoff's laws in a multi-loop circuit.",
        "Compare diode, BJT and MOSFET behaviour in switching.",
        "Explain RC time constants and their experimental measurement.",
        "Analyze a voltage-divider circuit with a loaded output and explain when the ideal divider formula fails.",
        "Explain semiconductor doping and how a PN junction behaves under forward and reverse bias.",
        "Compare series and parallel RLC resonance, bandwidth and quality factor.",
    ],
    "music": [
        "Explain frequency ratios and musical intervals.",
        "Compare rhythm, meter, tempo and syncopation.",
        "Explain harmony and voice leading.",
        "Explain how overtone spectra influence timbre even when two instruments play the same pitch.",
        "Compare equal temperament with just intonation and explain the trade-offs in modulation.",
        "Analyze how dynamics, articulation and phrasing shape musical interpretation.",
    ],
    "history": [
        "Compare primary and secondary sources and evaluate provenance.",
        "Distinguish chronology, causation and historical significance.",
        "Explain how historians assess competing interpretations.",
        "Explain how archaeology, oral history and written archives can corroborate or contradict one another.",
        "Analyze how economic structures and institutions shape historical change without reducing events to one cause.",
        "Compare historical memory, commemoration and academic historiography.",
    ],
    "computer_science": [
        "Compare arrays, linked lists, hash tables and trees.",
        "Explain time complexity using best, average and worst cases.",
        "Describe compiler stages and the role of static analysis.",
        "Explain how memory allocation, stack frames and garbage collection affect program execution.",
        "Compare process isolation, containers and virtual machines as execution boundaries.",
        "Analyze how database transactions use atomicity, consistency, isolation and durability.",
    ],
    "business_management": [
        "Compare strategic, tactical and operational decisions.",
        "Explain customer discovery versus willingness-to-pay validation.",
        "Analyze how incentives and feedback affect team performance.",
        "Compare functional, divisional, matrix and network organizational structures.",
        "Explain how segmentation, targeting and positioning guide product strategy.",
        "Analyze the difference between revenue, contribution margin, operating profit and cash flow.",
    ],
    "accounting_finance": [
        "Explain how the three core financial statements connect.",
        "Compare accrual and cash accounting with an example.",
        "Explain compound interest and present value.",
        "Explain how depreciation methods affect profit, assets and cash flow presentation.",
        "Compare liquidity, solvency, profitability and efficiency ratios and their limitations.",
        "Explain risk-return trade-offs, diversification and the time value of money.",
    ],
    "psychology": [
        "Compare classical, operant and observational learning.",
        "Explain working memory versus long-term memory.",
        "Distinguish correlation, confounding and experimental control.",
        "Compare reliability, construct validity and criterion validity in psychological measurement.",
        "Explain cognitive biases in judgment and distinguish heuristics from systematic errors.",
        "Analyze how research ethics, informed consent and debriefing protect participants.",
    ],
    "sociology_anthropology": [
        "Compare norms, values, roles and institutions.",
        "Compare participant observation and survey research.",
        "Explain how social stratification persists across generations.",
        "Explain how kinship systems organize social relationships across cultures.",
        "Compare functionalist, conflict and symbolic-interactionist explanations of institutions.",
        "Analyze how ethnocentrism and cultural relativism affect interpretation of field evidence.",
    ],
    "political_science": [
        "Compare parliamentary and presidential systems.",
        "Explain how electoral systems translate votes into representation.",
        "Explain separation of powers and checks and balances.",
        "Compare pluralist, elite and institutional approaches to political power.",
        "Explain the difference between legitimacy, authority, sovereignty and state capacity.",
        "Analyze how public policy moves from agenda setting through implementation and evaluation.",
    ],
    "philosophy_ethics": [
        "Compare consequentialist, deontological and virtue ethics.",
        "Explain validity and soundness and identify a hidden premise.",
        "Distinguish descriptive and normative claims.",
        "Compare skepticism, rationalism and empiricism as approaches to knowledge.",
        "Explain the difference between necessary and sufficient conditions in philosophical argument.",
        "Analyze moral responsibility when agency is constrained by coercion or limited information.",
    ],
    "law": [
        "Compare legislation, precedent and delegated regulations.",
        "Explain jurisdiction and standards of proof at a high level.",
        "Explain why legal rules require interpretation in disputed cases.",
        "Compare civil and criminal proceedings in purpose, burden of proof and remedies at a general level.",
        "Explain the distinction between substantive and procedural law.",
        "Analyze how statutory interpretation can use text, context, purpose and precedent.",
    ],
    "engineering": [
        "Explain the engineering design cycle and verification.",
        "Compare stress, strain, stiffness and strength.",
        "Explain safety factors and design uncertainty.",
        "Compare finite element analysis, analytical models and physical prototyping as validation methods.",
        "Explain fatigue failure, fracture toughness and the role of cyclic loading.",
        "Analyze how tolerances, uncertainty and manufacturing variation affect system performance.",
    ],
    "health_sports_science": [
        "Explain aerobic and anaerobic energy systems.",
        "Compare reliability and validity in fitness assessment.",
        "Explain training overload, recovery and adaptation without personal medical advice.",
        "Explain how biomechanics uses force, torque and lever arms to analyze movement.",
        "Compare acute training response with chronic adaptation and explain recovery constraints.",
        "Analyze how measurement error and protocol design affect sport-performance testing.",
    ],
    "arts_design": [
        "Compare contrast, hierarchy, alignment and proximity.",
        "Explain hue, value and saturation.",
        "Compare raster and vector graphics.",
        "Compare grid systems, typographic hierarchy and responsive layout principles.",
        "Explain how accessibility contrast, legibility and visual balance interact in interface design.",
        "Analyze the design process from research and ideation through prototyping and evaluation.",
    ],
}

# One explicit notation/number/unit stress case per subject. These remain ephemeral
# prompts and are deliberately requested in Bengali output to exercise code-switching.
SEQUENCE_STRESS_CASES = {
    "mathematics": "বাংলায় শেখাও: 2x + 3 = 11 সমীকরণটি ধাপে ধাপে সমাধান করো। x, +, = এবং প্রতিটি সংখ্যার অর্থ ও স্বাভাবিক উচ্চারণ আলাদা করে বোঝাও।",
    "physics": "বাংলায় শেখাও: 2.0 kg ভরের বস্তুর উপর 10 N বল প্রয়োগ করলে F = ma ব্যবহার করে ত্বরণ বের করো। প্রতিটি সংখ্যা, প্রতীক এবং SI এককের উচ্চারণ ও অর্থ বোঝাও।",
    "chemistry": "বাংলায় শেখাও: 0.50 mol দ্রব 2.0 L দ্রবণে থাকলে C = n/V সূত্রে মোলার ঘনমাত্রা নির্ণয় করো। mol, L এবং mol/L-এর উচ্চারণ ও অর্থ বোঝাও।",
    "biology": "বাংলায় শেখাও: Hardy–Weinberg সমীকরণ p² + 2pq + q² = 1-এর প্রতিটি অংশের অর্থ এবং allele frequency কীভাবে বোঝায় তা ব্যাখ্যা করো।",
    "geography": "বাংলায় শেখাও: 1:50,000 মানচিত্রে 3.2 cm দূরত্ব বাস্তবে কত km হয় তা এককসহ হিসাব করো; scale, cm ও km-এর অর্থ ও উচ্চারণ বোঝাও।",
    "ict": "বাংলায় শেখাও: বাইনারি 101101₂ সংখ্যাটিকে দশমিকে রূপান্তর করো; প্রতিটি স্থানীয় মান, base-2 এবং base-10-এর অর্থ বোঝাও।",
    "statistics": "বাংলায় শেখাও: 4, 6, 8, 10 ডেটার mean নির্ণয় করো এবং x̄ = Σx/n সূত্রে প্রতিটি প্রতীক ও n-এর অর্থ বোঝাও।",
    "economics": "বাংলায় শেখাও: price elasticity = (%ΔQ)/(%ΔP) সূত্র ব্যবহার করে quantity 10% কমা এবং price 5% বাড়ার ক্ষেত্রে elasticity হিসাব করো; শতাংশ ও ঋণাত্মক চিহ্ন বোঝাও।",
    "bangla": "বাংলায় শেখাও: 'স্বাধীনতা', 'ব্যাকরণ' ও 'উচ্চারণ' শব্দগুলোর শুদ্ধ বানান, স্বাভাবিক উচ্চারণ, শব্দাংশ এবং অর্থ আলাদা করে বোঝাও।",
    "english": "বাংলায় শেখাও: English শব্দ 'through', 'thought' এবং 'though'-এর বানান ও উচ্চারণ কেন আলাদা তা ধ্বনি ও IPA উদাহরণ দিয়ে বোঝাও।",
    "electronics": "বাংলায় শেখাও: V = IR সূত্রে V = 12 V এবং R = 4 Ω হলে current নির্ণয় করো; volt, ampere, ohm এবং প্রতীকগুলোর উচ্চারণ ও অর্থ বোঝাও।",
    "astronomy": "বাংলায় শেখাও: redshift z = Δλ/λ₀ সূত্রে Δλ = 2 nm এবং λ₀ = 500 nm হলে z হিসাব করো; nm ও dimensionless ratio বোঝাও।",
    "music": "বাংলায় শেখাও: 3:2 frequency ratio কেন perfect fifth interval তৈরি করে তা ব্যাখ্যা করো; অনুপাত, frequency ও Hz-এর অর্থ ও উচ্চারণ বোঝাও।",
    "history": "বাংলায় শেখাও: একটি ঐতিহাসিক timeline-এ BCE, CE এবং বছর কীভাবে লেখা ও উচ্চারণ করা হয় তা উদাহরণসহ বোঝাও; তারিখকে কারণের প্রমাণ হিসেবে ধরে নিও না।",
    "computer_science": "বাংলায় শেখাও: একটি list-এ nটি item থাকলে linear search-এর worst-case comparison কেন O(n), এবং O(n)-এর প্রতীক ও উচ্চারণ কী তা ব্যাখ্যা করো।",
    "business_management": "বাংলায় শেখাও: revenue 1,000 টাকা এবং cost 750 টাকা হলে profit margin = profit/revenue × 100% হিসাব করো; টাকা, শতাংশ ও সূত্রের প্রতিটি অংশ বোঝাও।",
    "accounting_finance": "বাংলায় শেখাও: simple interest I = P × r × t সূত্রে P = 1,000 টাকা, r = 5% per year এবং t = 2 years হলে সুদ হিসাব করো; সময় ও rate-এর একক বোঝাও।",
    "psychology": "বাংলায় শেখাও: 1–5 Likert scale-এর পাঁচটি response কীভাবে সংখ্যায় encode হয় এবং ordinal data-কে interval data ধরে নেওয়ার সীমাবদ্ধতা কী তা বোঝাও।",
    "sociology_anthropology": "বাংলায় শেখাও: 200 জনের নমুনায় 80 জন একটি উত্তর দিলে sample proportion p = 80/200 = 0.40 কী বোঝায়; sample ও population আলাদা করো।",
    "political_science": "বাংলায় শেখাও: 100টি বৈধ ভোটের মধ্যে 52টি ভোট পেলে vote share 52% কীভাবে হিসাব হয়; vote share-কে আসনসংখ্যার সমান ধরে নিও না।",
    "philosophy_ethics": "বাংলায় শেখাও: 'সব মানুষ মরণশীল; সক্রেটিস মানুষ; অতএব সক্রেটিস মরণশীল' যুক্তিতে premise ও conclusion আলাদা করে বোঝাও এবং প্রতিটি অংশের উচ্চারণ দাও।",
    "law": "বাংলায় শেখাও: একটি আইনি নথিতে ধারা 12(1)(a) এবং 2024-01-15 তারিখ কীভাবে পড়তে হয় তা বোঝাও; নির্দিষ্ট jurisdiction ছাড়া কোনো আইনি ফল অনুমান করো না।",
    "engineering": "বাংলায় শেখাও: stress σ = F/A সূত্রে F = 100 N এবং A = 0.01 m² হলে stress হিসাব করো; N, m² এবং Pa-এর উচ্চারণ ও একক বোঝাও।",
    "health_sports_science": "বাংলায় শেখাও: 400 m দূরত্ব 80 s-এ অতিক্রম করলে average speed = distance/time নির্ণয় করো; m/s এককের অর্থ ও উচ্চারণ বোঝাও।",
    "arts_design": "বাংলায় শেখাও: 16:9 aspect ratio এবং 4.5:1 contrast ratio কী বোঝায় তা ব্যাখ্যা করো; অনুপাতের প্রতিটি সংখ্যা ও accessibility contrast-এর অর্থ বোঝাও।",
}


_LEVEL_STEP_RANGES = {"beginner": (8,8), "intermediate": (6,6), "advanced": (5,5)}

def assess_lesson_structure(lesson, level):
    """Mechanical shape checks only; not a factual or learning-gain score."""
    if level not in _LEVEL_STEP_RANGES:
        raise ValueError("unsupported_level")
    low, high = _LEVEL_STEP_RANGES[level]
    steps = lesson.get("steps", []) if isinstance(lesson, dict) else []
    if not isinstance(steps, list):
        steps = []
    final_step = steps[-1] if steps and isinstance(steps[-1], dict) else {}
    final_draw = final_step.get("draw") if isinstance(final_step.get("draw"), dict) else {}
    final_say = final_step.get("say", "")
    final_board = final_draw.get("content", "")
    checks = {
      "title_present": bool(isinstance(lesson, dict) and isinstance(lesson.get("title"), str) and lesson["title"].strip()),
      "level_step_count": len(steps) == low,
      "spoken_explanation_each_step": bool(steps) and all(isinstance(s,dict) and isinstance(s.get("say"),str) and s["say"].strip() for s in steps),
      "board_content_each_step": bool(steps) and all(isinstance(s,dict) and isinstance(s.get("draw"),dict) and isinstance(s["draw"].get("content"), str) and s["draw"]["content"].strip() for s in steps),
      "final_step_is_question": bool(steps) and ("?" in str(final_say) or "?" in str(final_board) or "？" in str(final_say) or "？" in str(final_board)),
    }
    return {"checks":checks,"score":sum(checks.values()),"max_score":5,
            "score_semantics":"structure_only_not_factual_accuracy_or_learning_gain",
            "step_count":len(steps)}

def _semantic_reveal_map_status(unit):
    """Distinguish explicit maps, safe one-token mappings and missing required maps."""
    if not isinstance(unit, dict):
        return "invalid"
    write = unit.get("write")
    pronounce = unit.get("pronounce")
    if not isinstance(write, str) or not isinstance(pronounce, str):
        return "invalid"
    if unit.get("reveal") is None:
        if len(write.split()) == 1 and len(pronounce.split()) == 1:
            return "not_required"
        return "missing"
    reveal = unit.get("reveal")
    if (not isinstance(reveal, list) or not 1 <= len(reveal) <= 12
            or not isinstance(write, str) or not isinstance(pronounce, str)):
        return "invalid"
    mapped_write, mapped_speech = [], []
    for fragment in reveal:
        if not isinstance(fragment, dict):
            return "invalid"
        fragment_write = fragment.get("write")
        fragment_spoken = fragment.get("spoken")
        if (not isinstance(fragment_write, str) or not fragment_write.strip()
                or len(fragment_write.strip()) > 80
                or not isinstance(fragment_spoken, str) or not fragment_spoken.strip()
                or len(fragment_spoken.strip()) > 100):
            return "invalid"
        mapped_write.extend(fragment_write.split())
        mapped_speech.extend(fragment_spoken.split())
    return "valid" if (
        mapped_write == write.split() and mapped_speech == pronounce.split()
    ) else "invalid"


def assess_teaching_sequence(lesson):
    """Strict mechanical checks for the new board/audio teaching contract.

    This cannot judge whether a pronunciation sounds correct or whether an
    explanation is semantically true; those remain human/oracle review tasks.
    """
    steps = lesson.get("steps", []) if isinstance(lesson, dict) else []
    step_results = []
    for index, step in enumerate(steps, 1):
        draw = step.get("draw") if isinstance(step, dict) else None
        board = draw.get("content") if isinstance(draw, dict) else None
        sequence = step.get("sequence") if isinstance(step, dict) else None
        valid_units = isinstance(sequence, list) and 1 <= len(sequence) <= 4
        unit_checks = []
        reveal_map_statuses = []
        if valid_units:
            for unit in sequence:
                if not isinstance(unit, dict):
                    unit_checks.append({"write": False, "pronounce": False, "explain": False})
                    reveal_map_statuses.append("invalid")
                    continue
                write = unit.get("write")
                pronounce = unit.get("pronounce")
                explain = unit.get("explain")
                unit_checks.append({
                    "write": isinstance(write, str) and bool(write.strip()) and len(write.strip()) <= 120,
                    "pronounce": isinstance(pronounce, str) and bool(pronounce.strip()) and len(pronounce.strip()) <= 240,
                    "explain": isinstance(explain, str) and bool(explain.strip()) and len(explain.strip()) <= 360,
                })
                reveal_map_statuses.append(_semantic_reveal_map_status(unit))
        reconstructs = False
        if valid_units and isinstance(board, str):
            writes = [u.get("write", "") if isinstance(u, dict) else "" for u in sequence]
            reconstructed = " ".join(" ".join(writes).split())
            reconstructs = reconstructed == " ".join(board.split())
        explanation_is_not_echo = bool(unit_checks) and all(
            isinstance(u, dict)
            and isinstance(u.get("explain"), str)
            and " ".join(u["explain"].split()).casefold() not in {
                " ".join(str(u.get("write", "")).split()).casefold(),
                " ".join(str(u.get("pronounce", "")).split()).casefold(),
            }
            for u in sequence
        ) if valid_units else False
        progressive_units = bool(
            valid_units and isinstance(board, str)
            and (len(board.split()) <= 1 or len(sequence) >= 2)
            and all(
                isinstance(unit, dict)
                and 1 <= len(str(unit.get("write", "")).split()) <= 3
                for unit in sequence
            )
        )
        checks = {
            "sequence_present_and_bounded": valid_units,
            "write_pronounce_explain_fields_valid": bool(unit_checks) and all(all(v.values()) for v in unit_checks),
            "write_units_reconstruct_board_exactly": reconstructs,
            "board_is_split_into_small_progressive_units": progressive_units,
            "explanation_adds_meaning_not_verbatim_echo": explanation_is_not_echo,
            "no_missing_required_semantic_reveal_maps": all(status != "missing" for status in reveal_map_statuses),
            "no_invalid_semantic_reveal_maps": all(status != "invalid" for status in reveal_map_statuses),
        }
        step_results.append({
            "step": index,
            "checks": checks,
            "score": sum(checks.values()),
            "max_score": len(checks),
            "unit_count": len(sequence) if valid_units else 0,
            "semantic_reveal_map_statuses": reveal_map_statuses,
            "unit_field_failures": [
                {"unit": unit_index, "failed_fields": [key for key, ok in check.items() if not ok]}
                for unit_index, check in enumerate(unit_checks, 1) if not all(check.values())
            ],
        })
    checks = {
        "all_steps_have_valid_teaching_sequences": bool(step_results) and all(
            all(result["checks"].values()) for result in step_results
        ),
        "minimum_three_steps": len(steps) >= 3,
    }
    reveal_statuses = [
        status
        for result in step_results
        for status in result.get("semantic_reveal_map_statuses", [])
    ]
    reveal_valid = reveal_statuses.count("valid")
    reveal_missing = reveal_statuses.count("missing")
    reveal_invalid = reveal_statuses.count("invalid")
    reveal_not_required = reveal_statuses.count("not_required")
    reveal_required = reveal_valid + reveal_missing + reveal_invalid
    return {
        "checks": checks,
        "semantic_reveal_map": {
            "valid_units": reveal_valid,
            "missing_units": reveal_missing,
            "invalid_units": reveal_invalid,
            "not_required_units": reveal_not_required,
            "required_units": reveal_required,
            "total_units": len(reveal_statuses),
            "coverage": round(reveal_valid / reveal_required, 4) if reveal_required else 1.0,
        },
        "score": sum(checks.values()),
        "max_score": len(checks),
        "contract_valid": all(checks.values()),
        "step_results": step_results,
        "human_pronunciation_review_required": True,
        "human_semantic_reveal_review_required": True,
        "semantic_explanation_review_required": True,
        "factual_board_grounding_review_required": True,
        "score_semantics": "mechanical_contract_only_not_pronunciation_accuracy_or_factual_truth",
    }


def benchmark_language(subject: str, subject_index: int, index: int, question: str) -> str:
    """Alternate core prompt language across subjects; keep notation stress in Bengali."""
    is_stress_case = question == SEQUENCE_STRESS_CASES.get(subject)
    return "Bengali" if (
        subject == "bangla" or is_stress_case or (index + subject_index) % 2 == 0
    ) else "English"


def build_benchmark_cases(subjects=None, cases_per_subject=None):
    """Return the full corpus or a bounded, deterministic subject pilot."""
    combined = {**TOPIC_CASES, **ADDITIONAL_SUBJECT_CASES}
    all_cases = {
        subject: questions + [SEQUENCE_STRESS_CASES[subject]]
        for subject, questions in combined.items()
    }
    if subjects is not None and str(subjects).strip():
        requested = {
            item.strip().lower()
            for item in str(subjects).split(",")
            if item.strip()
        }
        if not requested:
            raise ValueError("at_least_one_subject_is_required")
        unknown = sorted(requested - set(all_cases))
        if unknown:
            raise ValueError("unknown_subjects: " + ", ".join(unknown))
        all_cases = {
            subject: questions for subject, questions in all_cases.items()
            if subject in requested
        }
    if cases_per_subject is not None:
        if isinstance(cases_per_subject, bool) or not isinstance(cases_per_subject, int) or cases_per_subject < 1:
            raise ValueError("cases_per_subject_must_be_positive_integer")
        for subject, questions in all_cases.items():
            if cases_per_subject == 1 or len(questions) <= cases_per_subject:
                all_cases[subject] = questions[:cases_per_subject]
            else:
                # Keep the final Bengali notation/unit stress case while sampling
                # the earliest cases for predictable level/language coverage.
                all_cases[subject] = questions[:cases_per_subject - 1] + [questions[-1]]
    return all_cases


def human_review_template():
    return {"scale":"0=unacceptable, 1=weak, 2=partial, 3=good, 4=excellent",
      "scores_0_to_4":{k:None for k in (
       "factual_accuracy","conceptual_completeness","reasoning_validity",
       "level_appropriateness","examples_and_transfer","misconception_prevention",
       "active_recall","spoken_language_quality","board_visual_quality",
       "uncertainty_and_source_honesty")},
      "critical_error":None,"reviewer_notes":""}



def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="subject-topic-benchmark.json")
    parser.add_argument("--checkpoint", default="subject-topic-benchmark.checkpoint.json")
    parser.add_argument("--resume-from", default=None,
                        help="Resume only mechanically valid cases from a prior report or checkpoint.")
    parser.add_argument("--subjects", default=None,
                        help="Optional comma-separated subject subset for a controlled live pilot.")
    parser.add_argument("--cases-per-subject", type=int, default=None,
                        help="Optional bounded pilot size per subject; keeps the final notation/unit stress case.")
    parser.add_argument("--max-rate-limit-wait", type=int,
                        default=int(os.getenv("MINDLOOM_BENCHMARK_MAX_RATE_LIMIT_WAIT_SECONDS", "60")))
    parser.add_argument("--min-request-interval", type=int,
                        default=int(os.getenv("MINDLOOM_BENCHMARK_MIN_REQUEST_INTERVAL_SECONDS", "60")),
                        help="Minimum seconds between live provider lesson requests.")
    args = parser.parse_args()
    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is required; no live benchmark was run.")
    ai = AIEngine()
    if not ai.client:
        raise SystemExit("Groq client initialization failed; no live benchmark was run.")

    core = GlobalCore()
    try:
        all_cases = build_benchmark_cases(args.subjects, cases_per_subject=args.cases_per_subject)
    except ValueError as exc:
        raise SystemExit(str(exc))
    expected_total = sum(len(questions) for questions in all_cases.values())
    checkpoint = load_checkpoint(args.resume_from)
    # A selected-subject pilot must not silently import valid cases from subjects
    # outside its declared scope; retain them in the checkpoint for later full runs.
    saved_valid = {
        identifier: case
        for identifier, case in reusable_cases(checkpoint).items()
        if case.get("subject") in all_cases
    }
    checkpoint["cases"] = checkpoint.get("cases", {})
    for identifier, saved_case in saved_valid.items():
        checkpoint["cases"][identifier] = saved_case
    atomic_write_json(args.checkpoint, checkpoint)
    report = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "benchmark_version": "5.2",
        "mode": "live_groq_model_aware_resumable_teaching_sequence_contract",
        "prompt_count": expected_total,
        "cases_per_subject_limit": args.cases_per_subject,
        "pilot_sampling_policy": "A one-case pilot selects the first core question per subject; bounded pilots of 2+ cases keep the first N-1 prompts plus the final Bengali notation/unit stress case per subject.",
        "sequence_stress_cases": len(SEQUENCE_STRESS_CASES),
        "language_coverage": "The full corpus includes English and Bengali prompts plus one Bengali notation/number/unit stress case per subject; selected pilot language distribution is recorded per case.",
        "subjects_with_prompt_coverage": sorted(all_cases),
        "subjects_without_prompt_coverage": sorted(set(core.subjects) - set(all_cases)),
        "subject_count": len(all_cases),
        "registered_engine_count": len(core.subjects),
        "registered_engines": list(core.subjects),
        "lesson_generator": "AIEngine.generate_lesson",
        "scope_note": (
            "This measures real Groq-backed shared lesson generation across the selected subject contexts. "
            "Subject-engine registration is not engine execution. Automated checks validate exact level length, granular board units, "
            "write/pronounce/explain fields, required semantic reveal maps and board reconstruction; they cannot certify pronunciation accuracy, semantic correctness or factual truth."
        ),
        "test_inputs_persisted_as_knowledge": False,
        "checkpoint_semantics": "Benchmark evaluation cache only; never learner lesson history, curriculum or student data.",
        "model_token_budget_policy": "GPT-OSS uses model-specific lesson caps; Qwen uses 900-token chunks with at most two separately paced JSON continuations. Overrides use MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS JSON.",
        "concurrency": 1,
        "human_review_rubric": human_review_template(),
        "cases": [],
    }

    # A prior report/checkpoint contributes only cases that passed the strict contract.
    report["cases"].extend(saved_valid.values())
    completed_ids = set(saved_valid)
    blocked_models = set()
    blocked_daily_quota_models = set()
    blocked_output_truncation_models = set()
    truncation_counts = {}
    for saved in saved_valid.values():
        for attempt in saved.get("generation_attempts", []):
            if attempt.get("reason") == "daily_quota_exhausted":
                blocked_models.add(attempt.get("model"))
                blocked_daily_quota_models.add(attempt.get("model"))

    paused = False
    pause_reason = None
    max_wait = max(0, args.max_rate_limit_wait)
    min_request_interval = max(0, args.min_request_interval)
    last_provider_request_at = None

    def wait_for_provider_window():
        nonlocal last_provider_request_at
        if last_provider_request_at is not None and min_request_interval:
            elapsed_since_request = time.monotonic() - last_provider_request_at
            wait_for_window = min_request_interval - elapsed_since_request
            if wait_for_window > 0:
                time.sleep(wait_for_window)
        last_provider_request_at = time.monotonic()

    for subject_index, (subject, questions) in enumerate(all_cases.items()):
        for index, question in enumerate(questions, 1):
            level = ("beginner", "intermediate", "advanced")[(index - 1) % 3]
            language = benchmark_language(subject, subject_index, index, question)
            identifier = case_id(subject, index, question, level, language)
            if identifier in completed_ids:
                print(f"[{subject} {index}/{len(questions)}] RESUME SKIP (validated checkpoint)", flush=True)
                continue
            available_models = [name for name in ai.models if name not in blocked_models]
            if not available_models:
                paused = True
                pause_reason = "all_models_blocked_by_daily_quota_or_repeated_output_truncation"
                break

            started = time.monotonic()
            lesson = None
            attempts_for_case = []
            retry_count = 0
            while True:
                lesson = ai.generate_lesson(
                    subject=subject,
                    topic=question,
                    voice_lang=language,
                    level=level,
                    reference=None,
                    intent="analyze" if index % 3 == 0 else "explain",
                    include_diagnostics=True,
                    model_token_budgets=model_token_budgets(level),
                    blocked_models=blocked_models,
                    before_provider_request=wait_for_provider_window,
                )
                attempts_for_case = lesson.get("_generation_attempts", lesson.get("generation_attempts", [])) if isinstance(lesson, dict) else []
                for attempt in attempts_for_case:
                    reason = attempt.get("reason")
                    model = attempt.get("model")
                    if reason == "daily_quota_exhausted":
                        blocked_models.add(model)
                        blocked_daily_quota_models.add(model)
                    elif reason == "output_truncated" and model:
                        truncation_counts[model] = truncation_counts.get(model, 0) + 1
                        # One unusually long question should not disable a model; two
                        # truncations at the full configured budget are enough evidence
                        # to stop spending the run's remaining quota on that model.
                        if truncation_counts[model] >= 2:
                            blocked_models.add(model)
                            blocked_output_truncation_models.add(model)
                usable = isinstance(lesson, dict) and isinstance(lesson.get("steps"), list)
                if usable:
                    break

                rate_attempts = [
                    item for item in attempts_for_case
                    if item.get("reason") in ("minute_token_limit", "rate_limit")
                ]
                if not rate_attempts:
                    break
                retry_values = [
                    item.get("retry_after_seconds") for item in rate_attempts
                    if isinstance(item.get("retry_after_seconds"), (int, float))
                ]
                if not retry_values:
                    paused = True
                    pause_reason = "rate_limit_without_retry_after"
                    break
                wait_seconds = max(retry_values)
                if wait_seconds > max_wait or retry_count >= 2:
                    paused = True
                    pause_reason = "retry_after_exceeds_safe_wait_or_retry_budget"
                    break
                # Respect the provider's Retry-After; do not guess a delay.
                time.sleep(wait_seconds + 0.25)
                retry_count += 1
            if paused:
                break

            elapsed = round(time.monotonic() - started, 3)
            usable = isinstance(lesson, dict) and isinstance(lesson.get("steps"), list)
            assessment = assess_lesson_structure(lesson, level) if usable else {
                "checks": {}, "score": 0, "max_score": 5,
                "score_semantics": "structure_only_not_factual_accuracy_or_learning_gain", "step_count": 0
            }
            sequence_assessment = assess_teaching_sequence(lesson) if usable else {
                "checks": {}, "score": 0, "max_score": 2, "contract_valid": False,
                "step_results": [], "human_pronunciation_review_required": True,
                "semantic_explanation_review_required": True,
                "factual_board_grounding_review_required": True,
                "score_semantics": "mechanical_contract_only_not_pronunciation_accuracy_or_factual_truth"
            }
            structure_contract_valid = bool(usable and assessment["score"] == assessment["max_score"])
            contract_valid = bool(structure_contract_valid and sequence_assessment["contract_valid"])
            failure_classes = sorted({
                item.get("reason", "provider_error")
                for item in attempts_for_case
                if item.get("status") in ("error", "rejected")
            })
            case = {
                "case_id": identifier,
                "subject": subject,
                "round": index,
                "question": question,
                "level": level,
                "language": language,
                "registered_subject_engine": subject in core.subjects,
                "subject_engine_executed_for_lesson": False,
                "lesson_generated": usable,
                "fallback_or_unavailable": not usable,
                "failure_classes": failure_classes,
                "model": lesson.get("_model") if usable else None,
                "source_supported": bool(lesson.get("_source_supported", False)) if usable else False,
                "grounded": bool(lesson.get("_grounded", False)) if usable else False,
                "structure_assessment": assessment,
                "teaching_sequence_assessment": sequence_assessment,
                "structure_contract_valid": structure_contract_valid,
                "teaching_sequence_contract_valid": contract_valid,
                "generation_attempts": attempts_for_case,
                "elapsed_seconds": elapsed,
                "lesson": lesson if usable else None,
                "human_review": human_review_template(),
            }
            report["cases"].append(case)
            checkpoint.setdefault("cases", {})[identifier] = case
            atomic_write_json(args.checkpoint, checkpoint)
            print(
                f"[{subject} {index}/{len(questions)}] "
                f"{'CONTRACT PASS' if contract_valid else 'CONTRACT FAIL'}; "
                f"sequence {sequence_assessment['score']}/{sequence_assessment['max_score']}; "
                f"structure {assessment['score']}/5 ({elapsed}s)",
                flush=True,
            )
        if paused:
            break

    cases = report["cases"]
    attempts = [attempt for case in cases for attempt in case.get("generation_attempts", [])]
    first_attempts = [case["generation_attempts"][0] for case in cases if case.get("generation_attempts")]
    model_names = sorted({str(attempt.get("model") or "unknown") for attempt in attempts})
    summary = {
        "expected_total": expected_total,
        "total": len(cases),
        "completed": sum(bool(case.get("lesson_generated")) for case in cases),
        "generated": sum(bool(case.get("lesson_generated")) for case in cases),
        "failed": sum(not case.get("lesson_generated") for case in cases),
        "pending": max(0, expected_total - sum(
            1 for case in cases if case.get("teaching_sequence_contract_valid") is True
        )),
        "sequence_contract_passed": sum(case.get("teaching_sequence_contract_valid") is True for case in cases),
        "sequence_contract_failed": sum(case.get("teaching_sequence_contract_valid") is not True for case in cases),
        "fallback_or_unavailable": sum(bool(case.get("fallback_or_unavailable")) for case in cases),
        "average_structure_score": round(sum(case["structure_assessment"]["score"] for case in cases) / len(cases), 3) if cases else 0,
        "average_sequence_contract_score": round(sum(case["teaching_sequence_assessment"]["score"] for case in cases) / len(cases), 3) if cases else 0,
        "sequence_contract_score_max": 2,
        "paused": paused,
        "pause_reason": pause_reason,
        "blocked_daily_quota_models": sorted(blocked_daily_quota_models),
        "blocked_output_truncation_models": sorted(blocked_output_truncation_models),
        "output_truncation_counts_by_model": dict(sorted(truncation_counts.items())),
        "minimum_provider_request_interval_seconds": min_request_interval,
        "language_distribution": {
            language: sum(case.get("language") == language for case in cases)
            for language in ("English", "Bengali")
        },
        "model_attempts": {
            "total": len(attempts),
            "accepted": sum(item.get("status") == "accepted" for item in attempts),
            "rejected": sum(item.get("status") == "rejected" for item in attempts),
            "errors": sum(item.get("status") == "error" for item in attempts),
            "first_attempts": len(first_attempts),
            "first_attempt_accepted": sum(item.get("status") == "accepted" for item in first_attempts),
            "first_attempt_rejected": sum(item.get("status") == "rejected" for item in first_attempts),
            "first_attempt_errors": sum(item.get("status") == "error" for item in first_attempts),
            "by_model": {
                model: {
                    "accepted": sum(item.get("model") == model and item.get("status") == "accepted" for item in attempts),
                    "rejected": sum(item.get("model") == model and item.get("status") == "rejected" for item in attempts),
                    "errors": sum(item.get("model") == model and item.get("status") == "error" for item in attempts),
                } for model in model_names
            },
        },
        "human_review_completed": sum(bool(case.get("human_review", {}).get("reviewer_notes")) for case in cases),
        "learning_gain_measured": False,
        "per_subject": {
            subject: {
                "total": sum(case.get("subject") == subject for case in cases),
                "generated": sum(case.get("subject") == subject and case.get("lesson_generated") for case in cases),
                "sequence_contract_passed": sum(case.get("subject") == subject and case.get("teaching_sequence_contract_valid") is True for case in cases),
                "sequence_contract_failed": sum(case.get("subject") == subject and case.get("teaching_sequence_contract_valid") is not True for case in cases),
                "mean_structure_score": round(
                    sum(case["structure_assessment"]["score"] for case in cases if case.get("subject") == subject)
                    / max(1, sum(case.get("subject") == subject for case in cases)), 3
                ),
            } for subject in all_cases
        },
        "pass_semantics": "Exit code 0 requires all expected live lessons to generate and pass mechanical sequence-contract checks. This does not certify pronunciation, factual accuracy, teaching quality, voice resilience or learning gain.",
    }
    report["summary"] = summary
    report["incomplete"] = paused or summary["sequence_contract_passed"] < expected_total
    report["checkpoint_file"] = args.checkpoint
    atomic_write_json(args.output, report)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if paused:
        return 2
    return 0 if summary["sequence_contract_passed"] == expected_total else 1

if __name__ == "__main__":
    raise SystemExit(main())
