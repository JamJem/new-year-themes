import { makeColors } from '../../make-colors.js'
import { thumb } from '../theme'
import type { Theme } from '../theme'
import { SCENE } from './scene'

const made = makeColors({
  label: 'New Year night',
  only: 'dark',
  roles: { accent: '#d8a24a', danger: '#e0564f', success: '#6fae84', warning: '#e2b04a', pro: '#a79bd6' },
  dark: {
    gray: {
      anchors: {
        'surface-0': '#0b0b0d',
        'surface-1': '#111114',
        'surface-2': '#16161a',
        'surface-3': '#1a1a1f',
        'text-primary': '#f0f0f3',
        'text-secondary': '#cbcbd3',
        'text-muted': '#a2a2ae',
      },
    },
  },
})

const { inputs } = made.theme

export const night: Theme = {
  id: 'new-year-night',
  title: { ru: 'Ночь: поезд', en: 'Night train' },
  scene: SCENE,
  thumb: thumb(
    '<stop offset="0" stop-color="#050507"/><stop offset="1" stop-color="#2b2b33"/>',
    '<circle cx="34" cy="18" r="9" fill="#e6d9b4"/><path d="M0 52l26-26 18 20 22-24 24 26 18-16 24 20v24H0z" fill="#4a4a55"/><path d="M0 60h132v4H0z" fill="#dfe3ee"/><path d="M0 64h132v12H0z" fill="#25262f"/><path d="M22 47h26v11H22zM51 47h26v11H51zM80 50h9v8h-9zM91 43h11v15H91zM102 48h20v10h-20z" fill="#8f2a38"/><path d="M25 50h5v4h-5zM33 50h5v4h-5zM41 50h5v4h-5zM54 50h5v4h-5zM62 50h5v4h-5zM70 50h5v4h-5zM94 46h5v5h-5z" fill="#ffd98a"/><path d="M115 41h4v7h-4z" fill="#c9a45a"/>',
  ),
  look: {
    colors: { ...made.theme, inputs: { ...inputs, dark: { ...inputs.dark, 'bg-user-message': '#3a2320', 'text-user-message': '#fbe9e0' } } },
    backdrop: { scene: 'new-year-night', glass: { blur: 8, tint: '#0b0b0d', opacity: 0.5 } },
    overrideColorScheme: 'dark',
  },
  problems: made.problems,
  alt: {
    ru: { idle: 'Новогодняя ночь: горы, каменный мост через озеро и тихий снег', busy: 'Новогодняя ночь: по мосту едет поезд с горящими окнами', waiting: 'Новогодняя ночь: над горами салют, Claude ждёт ответа' },
    en: { idle: 'New Year night: mountains, a stone bridge over a lake and quiet snow', busy: 'New Year night: a train with lit windows crosses the bridge', waiting: 'New Year night: fireworks over the mountains, Claude is waiting for an answer' },
  },
}
