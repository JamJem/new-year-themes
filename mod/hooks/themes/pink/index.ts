import { makeColors } from '../../make-colors.js'
import { thumb } from '../theme'
import type { Theme } from '../theme'
import { SCENE } from './scene'

const made = makeColors({
  label: 'New Year in Japan',
  only: 'light',
  roles: { accent: '#b8325f', danger: '#b3203a', success: '#2f7a5c', warning: '#a0620f', pro: '#7c4fa0' },
  light: {
    gray: {
      anchors: {
        'surface-0': '#fdeaf0',
        'surface-1': '#fef3f6',
        'surface-2': '#fffafb',
        'surface-3': '#fffafb',
        'text-primary': '#3a1826',
        'text-secondary': '#5a3343',
        'text-muted': '#74495a',
      },
    },
  },
})

const { inputs } = made.theme

export const pink: Theme = {
  id: 'new-year-pink',
  title: { ru: 'Розовая: фонарики', en: 'Pink lanterns' },
  scene: SCENE,
  thumb: thumb(
    '<stop offset="0" stop-color="#d9739f"/><stop offset="1" stop-color="#ffe4dc"/>',
    '<circle cx="44" cy="22" r="11" fill="#e8425a"/><path d="M0 60l44-34 48 34z" fill="#9a78b4"/><path d="M27 39l17-13 18 13-8 3-6-4-6 6-6-6z" fill="#fff"/><path d="M0 58h132v18H0z" fill="#f0afc6"/><path d="M24 44h34v4H24zM28 51h26v2H28zM30 46h3v20h-3zM49 46h3v20h-3z" fill="#a92a35"/><path d="M80 24h12v15H80zM104 38h14v18h-14zM100 10h8v10h-8z" fill="#ff9d5c"/><path d="M80 32h12v7H80zM104 48h14v8h-14zM100 16h8v4h-8z" fill="#ffd98a"/>',
  ),
  look: {
    colors: { ...made.theme, inputs: { ...inputs, light: { ...inputs.light, 'bg-user-message': '#fbd0de', 'text-user-message': '#4d1a2e' } } },
    backdrop: { scene: 'new-year-pink', glass: { blur: 10, tint: '#fff5f8', opacity: 0.66 } },
    overrideColorScheme: 'light',
  },
  problems: made.problems,
  alt: {
    ru: { idle: 'Розовый рассвет: гора, красные ворота на озере и несколько бумажных фонариков', busy: 'Розовый рассвет: над озером поднимаются новые фонарики', waiting: 'Розовый рассвет: горят все фонарики, Claude ждёт ответа' },
    en: { idle: 'Pink dawn: a mountain, a red gate in the lake and a few paper lanterns', busy: 'Pink dawn: new lanterns rise over the lake', waiting: 'Pink dawn: every lantern is lit, Claude is waiting for an answer' },
  },
}
