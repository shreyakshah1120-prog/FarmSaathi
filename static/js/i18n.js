// Internationalization (i18n) setup
const LANGUAGES = [
  { code: 'en', native: 'English', english: 'English', flag: '🇮🇳' },
  { code: 'hi', native: 'हिन्दी', english: 'Hindi', flag: '🇮🇳' },
  { code: 'gu', native: 'ગુજરાતી', english: 'Gujarati', flag: '🇮🇳' },
  { code: 'te', native: 'తెలుగు', english: 'Telugu', flag: '🇮🇳' },
];

function getSelectedLanguage() {
  return localStorage.getItem('FarmSaathi_lang') || 'en';
}

function setSelectedLanguage(code) {
  localStorage.setItem('FarmSaathi_lang', code);
}

function ensureLanguageSelected() {
  // Simple check or initialization
  if (!localStorage.getItem('FarmSaathi_lang')) {
    localStorage.setItem('FarmSaathi_lang', 'en');
  }
}

function applyI18n() {
  // Apply language attributes or hooks if needed
  const lang = getSelectedLanguage();
  document.documentElement.lang = lang;
}
