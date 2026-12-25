import type { Lang, Mood, Stage } from '../types'
import { WORDS } from './words'

/** Один круг события: проезд поезда, полёт шаров, подъём фонариков. Такое же число в tools/events.py. */
export const LOOP_MS = 40_000
/** Столько тишины — и картинка замирает, чтобы не греть компьютер. */
export const QUIET_MS = 5 * 60_000
/** Кадров в секунду у движений. Такое же число в tools/grid.py. */
const FPS = 12
const DAY_MS = 86_400_000

/** Claude начал работать: событие начинается или продолжается, если ещё не доиграло. */
export function begin(stage: Stage, now: number): Stage {
  const isPlaying = stage.since > 0 && (stage.laps === 0 || now < stage.since + stage.laps * LOOP_MS)

  return { ...stage, mood: 'busy', since: isPlaying ? stage.since : now, laps: 0 }
}

/** Claude остановился: событие доигрывает текущий круг и больше не повторяется. */
export function settle(stage: Stage, mood: 'idle' | 'waiting', now: number): Stage {
  const isEndless = stage.since > 0 && stage.laps === 0

  return { ...stage, mood, since: stage.since, laps: isEndless ? Math.floor((now - stage.since) / LOOP_MS) + 1 : stage.laps }
}

/** Время картинки: без простоев. */
export function sceneTime(stage: Stage, now: number): number {
  return (stage.restAt ?? now) - (stage.lost ?? 0)
}

/** Замирает, если давно тихо и событие доиграло. */
export function rest(stage: Stage, now: number): Stage {
  const isPlaying = stage.since > 0 && (stage.laps === 0 || sceneTime(stage, now) < stage.since + stage.laps * LOOP_MS)

  if (stage.mood === 'busy' || stage.restAt !== undefined || isPlaying || now - (stage.quietAt ?? now) < QUIET_MS) {
    return stage
  }

  return { ...stage, restAt: now }
}

/** Новое состояние чата: замершая картинка оживает с того же места. */
export function follow(stage: Stage, status: Mood, now: number): Stage {
  if (stage.mood === status) {
    return stage
  }

  const { restAt, lost = 0, ...was } = stage
  const awake = { ...was, quietAt: now, lost: restAt === undefined ? lost : lost + now - restAt }

  return status === 'busy' ? begin(awake, sceneTime(awake, now)) : settle(awake, status, sceneTime(awake, now))
}

/** В январе и феврале — поздравление с наступившим годом, дальше — сколько дней до следующего. */
export function countdown(now: Date, lang: Lang): { year: number; caption: string } {
  const year = now.getFullYear()

  if (now.getMonth() < 2) {
    return { year, caption: WORDS[lang].greeting }
  }

  const days = Math.round((Date.UTC(year + 1, 0, 1) - Date.UTC(year, now.getMonth(), now.getDate())) / DAY_MS)

  return { year: year + 1, caption: WORDS[lang].left(days) }
}

const DIGITS = [
  ['.###.', '#...#', '#...#', '#...#', '.###.'],
  ['..#..', '.##..', '..#..', '..#..', '.###.'],
  ['.###.', '#...#', '...#.', '..#..', '#####'],
  ['####.', '....#', '.###.', '....#', '####.'],
  ['#..#.', '#..#.', '#####', '...#.', '...#.'],
  ['#####', '#....', '####.', '....#', '####.'],
  ['.###.', '#....', '####.', '#...#', '.###.'],
  ['#####', '....#', '...#.', '..#..', '..#..'],
  ['.###.', '#...#', '.###.', '#...#', '.###.'],
  ['.###.', '#...#', '.####', '....#', '.###.'],
]

const YEAR = { center: 1472, top: 246, size: 17, line: 12, step: 17 * 0.602 }

/** Цифры года из символов и подпись под ними. */
export function yearArt(year: number, caption: string): string {
  const left = YEAR.center - 11.5 * YEAR.step
  const digits = [...String(year)].map((digit, place) => {
    const rows = (DIGITS[Number(digit)] ?? []).map((row, y) => {
      const text = [...row].map((dot, x) => (dot === '.' ? ' ' : (x + y) % 2 === 1 ? '@' : '#')).join('').trimEnd()

      return `<text x="${(left + place * 6 * YEAR.step).toFixed(0)}" y="${YEAR.top + y * YEAR.line}">${text}</text>`
    })

    return `<g class="year y${place}" font-size="${YEAR.size}">${rows.join('')}</g>`
  })

  return `${digits.join('')}<text class="left" x="${YEAR.center}" y="328" text-anchor="middle">${caption}</text>`
}

/** Картинка для этого мгновения: движение продолжается с того места, где было. */
export function paint(source: string, stage: Stage, origin: number, now: number, lang: Lang): string {
  const { year, caption } = countdown(new Date(now), lang)
  const at = sceneTime(stage, now)
  // Ровно на кадре: тогда все движения меняются разом, и перерисовок меньше.
  const seconds = (from: number) => `-${(Math.round((Math.max(0, at - from) * FPS) / 1000) / FPS).toFixed(4)}`
  const values: Record<string, string> = {
    t: seconds(origin),
    r: stage.since === 0 ? '0' : seconds(stage.since),
    n: stage.since === 0 ? '0' : stage.laps === 0 ? 'infinite' : String(stage.laps),
    mood: stage.restAt === undefined ? stage.mood : `${stage.mood} m-rest`,
    year: yearArt(year, caption),
  }

  return source.replace(/@(t|r|n|mood|year)@/g, (mark, key: string) => values[key] ?? mark)
}
