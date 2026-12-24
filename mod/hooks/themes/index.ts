import type { ThemeName } from '../../types'
import type { Theme } from './theme'
import { day } from './day'
import { night } from './night'
import { pink } from './pink'

/** Новая тема: папка рядом, строка здесь, имя в types/index.d.ts и слова в words.ts. */
export const THEMES: Record<Exclude<ThemeName, 'off'>, Theme> = { night, day, pink }
