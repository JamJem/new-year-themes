/** Что сейчас делает чат: ждёт, работает или спрашивает. */
export type Mood = 'idle' | 'busy' | 'waiting'

export type Lang = 'ru' | 'en'

/** Папка темы в hooks/themes или 'off'. */
export type ThemeName = 'night' | 'day' | 'pink' | 'off'

/**
 * Состояние картинки. since — когда началось событие (0: ещё не было),
 * laps — сколько кругов ему осталось доиграть (0: идёт без конца).
 * quietAt — с какого времени в чате тихо, restAt — когда картинка замерла,
 * lost — сколько она простояла всего. since считается по времени картинки, без простоев.
 */
export type Stage = { mood: Mood; since: number; laps: number; quietAt?: number; restAt?: number; lost?: number }

declare module 'claude-code' {
  interface PluginState {
    'new-year-themes': { stage: Stage; origin: number; chosen: ThemeName; lang: Lang; isCardOpen: boolean; today: string }
  }
}
