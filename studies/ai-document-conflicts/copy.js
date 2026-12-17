'use strict'
document.getElementById('copy').addEventListener('click', async () => {
  const fa = document.documentElement.lang === 'fa'
  const output = document.getElementById('feedback')
  const prompt = document.getElementById('prompt')
  try {
    await navigator.clipboard.writeText(prompt.textContent)
    output.textContent = fa ? 'کپی شد.' : 'Copied.'
  } catch {
    const range = document.createRange()
    range.selectNodeContents(prompt)
    window.getSelection().removeAllRanges()
    window.getSelection().addRange(range)
    output.textContent = fa ? 'متن را با گزینهٔ کپی مرورگر بردارید.' : 'Use your browser’s Copy command.'
  }
})
