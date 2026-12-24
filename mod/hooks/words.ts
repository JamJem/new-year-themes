import type { Lang, ThemeName } from '../types'

type Words = {
  description: string
  title: string
  close: string
  otherLang: string
  pick: string
  off: string
  langSet: string
  chosen: (title: string) => string
  unknown: (word: string) => string
  left: (days: number) => string
  greeting: string
}

function russianDays(days: number): string {
  const tens = days % 100
  const ones = days % 10

  if (ones === 1 && tens !== 11) {
    return `остался ${days} день`
  }

  return `осталось ${days} ${ones >= 2 && ones <= 4 && (tens < 12 || tens > 14) ? 'дня' : 'дней'}`
}

export const WORDS: Record<Lang, Words> = {
  ru: {
    description: 'Новогодняя тема чата: ночь, день, розовая или выкл. Без слов — карточка с выбором',
    title: 'Новогодняя тема',
    close: 'Закрыть',
    otherLang: 'English',
    pick: 'Выбери тему на карточке над полем ввода.',
    off: 'Тема выключена.',
    langSet: 'Теперь по-русски.',
    chosen: title => `Тема: ${title}.`,
    unknown: word => `Нет темы «${word}». Есть: ночь, день, розовая, выкл.`,
    left: russianDays,
    greeting: 'С Новым годом!',
  },
  en: {
    description: 'New Year chat theme: night, day, pink or off. With no words, a card to pick from',
    title: 'New Year theme',
    close: 'Close',
    otherLang: 'Русский',
    pick: 'Pick a theme on the card above the message box.',
    off: 'Theme is off.',
    langSet: 'Now in English.',
    chosen: title => `Theme: ${title}.`,
    unknown: word => `No theme "${word}". Try: night, day, pink, off.`,
    left: days => (days === 1 ? '1 day to go' : `${days} days to go`),
    greeting: 'Happy New Year!',
  },
}

export const OFF_TITLE: Record<Lang, string> = { ru: 'Без темы', en: 'No theme' }

/** Слова после /new-year. */
export const NAMES: Record<string, ThemeName> = {
  'ночь': 'night', 'ночная': 'night', 'night': 'night',
  'день': 'day', 'дневная': 'day', 'day': 'day',
  'розовая': 'pink', 'розовый': 'pink', 'япония': 'pink', 'pink': 'pink',
  'выкл': 'off', 'off': 'off',
}

export const LANGS: Record<string, Lang> = { 'ru': 'ru', 'русский': 'ru', 'en': 'en', 'english': 'en' }
