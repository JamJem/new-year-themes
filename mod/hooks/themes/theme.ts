import type { ThemeSetArgs } from 'claude-code'

import type { Lang, Mood } from '../../types'

export type Theme = {
  /** Имя фона, по нему приложение просит картинку. */
  id: string
  title: Record<Lang, string>
  /** Большая картинка с метками, их заполняет paint. */
  scene: string
  /** Маленькая картинка для карточки, 132 на 76. */
  thumb: string
  look: ThemeSetArgs
  /** Что не так с цветами; пусто — всё в порядке. */
  problems: string[]
  /** Что нарисовано, для тех, кто не видит картинку. */
  alt: Record<Lang, Record<Mood, string>>
}

/** Оформление сообщений. Старые версии приложения его не знают. */
export const STYLE: ThemeSetArgs['style'] = {
  Heading: { fontFamily: ['serif'], fontWeight: 'medium' },
  UserMessage: { color: 'text-user-message', backgroundColor: 'bg-user-message', radius: [20, 20, 6, 20], paddingX: 16, paddingY: 10 },
  ToolUse: { fontFamily: ['mono'] },
}

/** Рамка маленькой картинки. */
export function thumb(sky: string, art: string): string {
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 132 76" width="132" height="76"><defs><linearGradient id="thumb-sky" x1="0" y1="0" x2="0" y2="1">${sky}</linearGradient><clipPath id="thumb-box"><rect width="132" height="76" rx="9"/></clipPath></defs><g clip-path="url(#thumb-box)"><rect width="132" height="76" fill="url(#thumb-sky)"/>${art}</g></svg>`
}
