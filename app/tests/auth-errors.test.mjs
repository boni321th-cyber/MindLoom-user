import assert from "node:assert/strict";
import test from "node:test";

import { authErrorMessage } from "../auth-errors.mjs";

test("compromised or leaked password errors are clear and safe", () => {
  for (const message of [
    "Password has been found in a data breach",
    "This password may have been compromised",
    "Password pwned according to policy",
  ]) {
    const output = authErrorMessage({ message }, "signup");
    assert.match(output, /পাসওয়ার্ডটি নিরাপদ নয়/);
    assert.doesNotMatch(output, new RegExp(message.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i"));
  }
});

test("weak-password validation does not expose provider text", () => {
  const output = authErrorMessage({
    message: "Password should be at least 12 characters",
  }, "signup");
  assert.equal(output, "পাসওয়ার্ডটি আরও দীর্ঘ ও শক্তিশালী করো।");
  assert.doesNotMatch(output, /12 characters/i);
});

test("weak_password code does not falsely claim the password was leaked", () => {
  assert.equal(
    authErrorMessage({ code: "weak_password", message: "Password should be stronger" }, "signup"),
    "পাসওয়ার্ডটি আরও দীর্ঘ ও শক্তিশালী করো।",
  );
});

test("invalid credentials produce a neutral sign-in message", () => {
  assert.equal(
    authErrorMessage({ code: "invalid_credentials", message: "Invalid login credentials" }),
    "ইমেইল বা পাসওয়ার্ড সঠিক নয়। আবার যাচাই করো।",
  );
});

test("network errors are explained without leaking provider details", () => {
  const output = authErrorMessage({ message: "TypeError: Failed to fetch" });
  assert.match(output, /সার্ভারের সঙ্গে সংযোগ হচ্ছে না/);
  assert.doesNotMatch(output, /TypeError|fetch/i);
});

test("unknown errors never echo raw backend messages", () => {
  const secretLikeMessage = "internal auth service detail: trace-123";
  const output = authErrorMessage({ message: secretLikeMessage }, "signup");
  assert.match(output, /অ্যাকাউন্ট তৈরি করা যায়নি/);
  assert.doesNotMatch(output, /trace-123|internal auth service/i);
});
