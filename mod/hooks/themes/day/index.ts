import { makeColors } from '../../make-colors.js'
import { thumb } from '../theme'
import type { Theme } from '../theme'
import { SCENE } from './scene'

const made = makeColors({
  label: 'New Year day',
  only: 'light',
  roles: { accent: '#1f6fb5', danger: '#c8322d', success: '#2a7a58', warning: '#a06a10', pro: '#6a55a8' },
  light: {
    gray: {
      anchors: {
        'surface-0': '#e9f2fb',
        'surface-1': '#f2f8fd',
        'surface-2': '#fafcff',
        'surface-3': '#fafcff',
        'text-primary': '#14263a',
        'text-secondary': '#34495f',
        'text-muted': '#4c6178',
      },
    },
  },
})

const { inputs } = made.theme

export const day: Theme = {
  id: 'new-year-day',
  title: { ru: 'День: шары', en: 'Balloon day' },
  scene: SCENE,
  thumb: thumb(
    '<stop offset="0" stop-color="#4f9fe4"/><stop offset="1" stop-color="#e6f3fd"/>',
    '<circle cx="112" cy="15" r="8" fill="#ffdc5e"/><path d="M0 56l28-26 20 20 24-24 26 26 14-12 20 16v20H0z" fill="#fff"/><path d="M0 60h132v16H0z" fill="#2f7d5c"/><circle cx="42" cy="29" r="15" fill="#c8283c"/><path d="M36 15h4v28h-4zM45 15h4v28h-4z" fill="#e8dcc8"/><path d="M39 10h6v4h-6z" fill="#e0b04a"/><path d="M38 49h8v6h-8z" fill="#9a6a3c"/><circle cx="86" cy="24" r="9" fill="#1f6f9c"/><path d="M77 22h18v4H77z" fill="#e0b04a"/><path d="M83 36h6v4h-6z" fill="#9a6a3c"/>',
  ),
  look: {
    colors: { ...made.theme, inputs: { ...inputs, light: { ...inputs.light, 'bg-user-message': '#cfe4f8', 'text-user-message': '#12304c' } } },
    backdrop: { scene: 'new-year-day', glass: { blur: 10, tint: '#f4f9ff', opacity: 0.66 } },
    overrideColorScheme: 'light',
  },
  problems: made.problems,
  alt: {
    ru: { idle: 'Зимний день: воздушные шары в виде ёлочных игрушек висят над лесом', busy: 'Зимний день: шары-игрушки летят над лесом', waiting: 'Зимний день: сыплется конфетти, Claude ждёт ответа' },
    en: { idle: 'Winter day: hot-air balloons shaped like ornaments hang over the forest', busy: 'Winter day: the ornament balloons fly over the forest', waiting: 'Winter day: confetti falls, Claude is waiting for an answer' },
  },
}
