const LEAKED_PASSWORD_PATTERN = /(leak(?:ed)?|compromis(?:ed)?|breach|pwned|haveibeenpwned)/i;
const WEAK_PASSWORD_PATTERN = /(weak|short|minimum|at least|characters?|length)/i;
const INVALID_CREDENTIALS_PATTERN = /(invalid login credentials|invalid credentials|email or password is incorrect)/i;
const NETWORK_PATTERN = /(failed to fetch|network request failed|fetch failed|network error)/i;

/**
 * Convert Supabase Auth errors into safe, learner-friendly Bengali messages.
 * Provider messages are never echoed to the UI because they can change and may
 * expose implementation details.
 */
export function authErrorMessage(error, mode = "login") {
  const message = typeof error?.message === "string" ? error.message : "";
  const code = typeof error?.code === "string" ? error.code.toLowerCase() : "";
  const context = `${code} ${message}`;

  if (
    code === "weak_password" ||
    code === "password_compromised" ||
    LEAKED_PASSWORD_PATTERN.test(context)
  ) {
    return "এই পাসওয়ার্ডটি নিরাপদ নয় বা আগে ফাঁস হয়েছে। নতুন ও আলাদা পাসওয়ার্ড বেছে নাও।";
  }

  if (WEAK_PASSWORD_PATTERN.test(message) && /password/i.test(message)) {
    return "পাসওয়ার্ডটি আরও দীর্ঘ ও শক্তিশালী করো।";
  }

  if (code === "invalid_credentials" || INVALID_CREDENTIALS_PATTERN.test(message)) {
    return "ইমেইল বা পাসওয়ার্ড সঠিক নয়। আবার যাচাই করো।";
  }

  if (NETWORK_PATTERN.test(message)) {
    return "সার্ভারের সঙ্গে সংযোগ হচ্ছে না। ইন্টারনেট সংযোগ যাচাই করে আবার চেষ্টা করো।";
  }

  if (mode === "signup") {
    return "অ্যাকাউন্ট তৈরি করা যায়নি। ইমেইল ও পাসওয়ার্ড যাচাই করে আবার চেষ্টা করো।";
  }
  return "সাইন ইন করা যায়নি। ইমেইল ও পাসওয়ার্ড যাচাই করে আবার চেষ্টা করো।";
}
