const languageButton = document.querySelector('.lang');
const officeName = document.querySelector('#office-name');

languageButton.hidden = false;
languageButton.addEventListener('click', () => {
  const nextLanguage = document.documentElement.lang === 'ja' ? 'en' : 'ja';
  document.documentElement.lang = nextLanguage;
  document.title = officeName.querySelector(`[lang="${nextLanguage}"]`).textContent;
  languageButton.setAttribute(
    'aria-label',
    nextLanguage === 'ja' ? 'Switch to English' : '日本語に切り替え',
  );
});
