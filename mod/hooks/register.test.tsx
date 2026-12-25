import type { On } from 'claude-code'
import { expect, mock, test } from 'claude-code/testing'

import { begin, countdown, follow, LOOP_MS, paint, QUIET_MS, rest, sceneTime, settle, yearArt } from './scene'
import { THEMES } from './themes'

const PLUGIN = 'new-year-themes'
const GLASS = { blur: 8, opacity: 0.5 }
const START = { cwd: '/', surface: 'desktop', isInteractive: true } as const
const backdrop = (scene: string) => ({ plugin: PLUGIN, component: 'Backdrop', props: { scene, plugin: PLUGIN, glass: GLASS } }) as const
const card = { plugin: PLUGIN, component: 'AbovePrompt', props: { hasSurvey: false, isCollapsed: false, isWorking: false, rows: 20, columns: 80 } }

/** Команда /new-year, как её набрал человек. */
const typed = (args: string) =>
  ({ command: 'new-year', args, origin: { kind: 'composer' }, presentation: { isFullscreen: true, columns: 80 } }) as const

/** Приложение понарошку: помнит, какой фон стоит, что сохранено и какой язык у системы. */
function app(on: On, saved: Record<string, unknown> = {}, system = 'ru_RU.UTF-8') {
  const seen = { scene: '', sets: [] as string[][], isStyleKnown: true, description: '' }
  on('env.get', () => ({ value: system }))
  on('store.get', (_, e) => ({ value: saved[e.key] }))
  on('store.set', (_, e) => {
    saved[e.key] = e.value
    return { value: undefined }
  })
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.state', (_, e) => ({ status: e.status }))
  on('command.register', (_, e) => {
    seen.description = String(e.description)
    return { value: { command: e.name } }
  })
  on('ui.log', () => ({ value: undefined }))
  on('theme.clear', () => {
    seen.scene = ''
    return { value: { isDrawn: true, requestId: 'theme' } }
  })
  on('theme.set', (_, e) => {
    seen.sets.push(Object.keys(e).sort())
    if (!seen.isStyleKnown && 'style' in e && e.style !== undefined) throw new Error('style is not known')
    seen.scene = e.backdrop !== undefined && 'scene' in e.backdrop ? String(e.backdrop.scene) : ''
    return { value: { isDrawn: true, requestId: 'theme' } }
  })
  return seen
}

test('картинка каждой темы меняется вместе с состоянием чата', async ($, on) => {
  mock.clock(on)
  app(on)
  await $.session.start(START)

  for (const surface of ['desktop', 'mobile'] as const) {
    for (const theme of Object.values(THEMES)) {
      for (const status of ['idle', 'busy', 'waiting'] as const) {
        await $.session.state(status === 'waiting' ? { status, waitingFor: 'input needed' } : { status })
        const ui = await $.ui.mount({ ...backdrop(theme.id), surface })
        const svg = await ui.find({ type: 'Svg' })
        expect(svg?.props.alt).toBe(theme.alt.ru[status])
        expect(String(svg?.props.source).includes(`class="m-${status}"`)).toBe(true)
        await ui.unmount()
      }
    }
  }
})

test('при старте ставится ночь и возвращается, если другой мод поставил свой фон', async ($, on) => {
  const clock = mock.clock(on)
  const seen = app(on)
  await $.session.start(START)
  expect(seen.scene).toBe('new-year-night')
  seen.scene = 'другой фон'
  await clock.advance(2500)
  expect(seen.scene).toBe('new-year-night')
})

test('без поддержки оформления остаются цвета и фон', async ($, on) => {
  mock.clock(on)
  const seen = app(on)
  seen.isStyleKnown = false
  await $.session.start(START)
  expect(seen.sets.length).toBe(2)
  expect(seen.sets[1]?.includes('style')).toBe(false)
  expect(seen.sets[1]?.includes('backdrop')).toBe(true)
})

test('команда понимает оба языка, выключает тему и помнит выбор', async ($, on) => {
  const clock = mock.clock(on)
  const saved: Record<string, unknown> = {}
  const seen = app(on, saved)
  await $.session.start(START)
  await $.command.run(typed('Розовая'))
  expect(seen.scene).toBe('new-year-pink')
  expect(saved.theme).toBe('pink')
  await $.command.run(typed('day'))
  expect(seen.scene).toBe('new-year-day')
  const wrong = await $.command.run(typed('constructor'))
  expect(String(wrong.text)).toMatch(/Нет темы/)
  await $.command.run(typed('выкл'))
  expect(seen.scene).toBe('')
  // Выключенная тема не возвращается сама.
  await clock.advance(2500)
  expect(seen.scene).toBe('')
})

test('язык берётся у системы, а выбранный запоминается', async ($, on) => {
  mock.clock(on)
  const saved: Record<string, unknown> = { theme: 'day' }
  const seen = app(on, saved, 'en_US.UTF-8')
  await $.session.start(START)
  expect(seen.scene).toBe('new-year-day')
  expect(seen.description).toMatch(/New Year/)
  const answer = await $.command.run(typed('ru'))
  expect(String(answer.text)).toMatch(/по-русски/)
  expect(saved.lang).toBe('ru')
})

test('на карточке есть картинки, выбор ставит тему и закрывает её', async ($, on) => {
  mock.clock(on)
  const seen = app(on)
  await $.session.start(START)

  for (const [surface, pictures] of [['desktop', 3], ['terminal', 0]] as const) {
    await $.command.run(typed(''))
    const ui = await $.ui.mount({ ...card, surface } as never)
    expect((await ui.findAll({ type: 'Svg' })).length).toBe(pictures)
    await ui.press({ key: 'pink' } as never)
    expect(seen.scene).toBe('new-year-pink')
    expect(await ui.find({ type: 'Button' })).toBeUndefined()
    await ui.unmount()
  }
})

test('через пять минут тишины картинка замирает, а потом продолжает с того же места', async ($, on) => {
  const clock = mock.clock(on)
  app(on)
  await $.session.start(START)
  const source = async () => {
    const ui = await $.ui.mount({ ...backdrop('new-year-night'), surface: 'desktop' })
    const svg = await ui.find({ type: 'Svg' })
    await ui.unmount()
    return String(svg?.props.source)
  }
  const time = (svg: string) => Number(/--t:-([\d.]+)s/.exec(svg)?.[1])
  await clock.advance(QUIET_MS - 90_000)
  expect((await source()).includes('class="m-idle"')).toBe(true)
  await clock.advance(3 * 60_000)
  const asleep = await source()
  expect(asleep.includes('class="m-idle m-rest"')).toBe(true)
  await clock.advance(60 * 60_000)
  expect(time(await source())).toBe(time(asleep))
  await $.session.state({ status: 'busy' })
  const awake = await source()
  expect(awake.includes('class="m-busy"')).toBe(true)
  expect(time(awake) - time(asleep) < 1).toBe(true)
})

test('картинка не замирает, пока Claude работает или событие не доиграло', () => {
  const busy = follow({ mood: 'idle', since: 0, laps: 0, quietAt: 0 }, 'busy', 1000)
  expect(rest(busy, 1000 + QUIET_MS * 3)).toBe(busy)
  const at = 1000 + QUIET_MS * 3
  const quiet = follow(busy, 'idle', at)
  expect(rest(quiet, at + QUIET_MS - 1)).toBe(quiet)
  const resting = rest(quiet, at + QUIET_MS)
  expect(resting.restAt).toBe(at + QUIET_MS)
  expect(rest({ ...quiet, laps: 1000 }, at + QUIET_MS).restAt).toBeUndefined()
  // Проснулась: поезд стартует сейчас по времени картинки, хотя она простояла час.
  const later = follow(resting, 'busy', at + QUIET_MS + 3_600_000)
  expect(later.lost).toBe(3_600_000)
  expect(later.since).toBe(sceneTime(later, at + QUIET_MS + 3_600_000))
})

test('все движения идут шагами: плавных, от которых греется компьютер, не осталось', () => {
  for (const theme of Object.values(THEMES)) {
    const smooth = [...theme.scene.matchAll(/animation:([\w-]+) [\d.]+s (?:linear|ease[\w-]*)/g)].map(found => String(found[1]))
    for (const name of smooth) {
      const frames = new RegExp(`@keyframes ${name}\\{((?:[^{}]*\\{[^{}]*\\})*)\\}`).exec(theme.scene)?.[1] ?? ''
      expect(`${name} ${(frames.match(/steps\(/g) ?? []).length}`).toBe(`${name} ${(frames.match(/\{/g) ?? []).length - 1}`)
    }
  }
})

test('событие продолжается, пока Claude работает, и доигрывает круг, когда он остановился', () => {
  const calm = { mood: 'idle', since: 0, laps: 0 } as const
  expect(settle(calm, 'waiting', 5000)).toEqual({ mood: 'waiting', since: 0, laps: 0 })
  const ride = begin(calm, 1000)
  expect(ride).toEqual({ mood: 'busy', since: 1000, laps: 0 })
  const ending = settle(ride, 'idle', 1000 + LOOP_MS * 1.5)
  expect(ending.laps).toBe(2)
  // Снова заработал на полпути: поезд едет дальше, а не прыгает в начало.
  expect(begin(ending, 1000 + LOOP_MS * 1.7)).toEqual({ mood: 'busy', since: 1000, laps: 0 })
  // Поезд уже уехал: выезжает новый, даже если прошло всего несколько секунд.
  expect(begin(ending, 1000 + LOOP_MS * 2 + 5000).since).toBe(1000 + LOOP_MS * 2 + 5000)
  expect(begin(ending, 1000 + LOOP_MS * 5).since).toBe(1000 + LOOP_MS * 5)
})

test('счётчик считает дни по местному времени и поздравляет', () => {
  const at = (...date: [number, number, number, number]) => new Date(...date)
  expect(countdown(at(2026, 11, 25, 1), 'ru')).toEqual({ year: 2027, caption: 'осталось 7 дней' })
  expect(countdown(at(2026, 11, 31, 23), 'ru').caption).toBe('остался 1 день')
  expect(countdown(at(2026, 11, 30, 0), 'ru').caption).toBe('осталось 2 дня')
  expect(countdown(at(2026, 11, 11, 0), 'ru').caption).toBe('остался 21 день')
  expect(countdown(at(2026, 11, 20, 12), 'ru').caption).toBe('осталось 12 дней')
  expect(countdown(at(2026, 11, 31, 23), 'en').caption).toBe('1 day to go')
  expect(countdown(at(2027, 0, 1, 0), 'ru')).toEqual({ year: 2027, caption: 'С Новым годом!' })
  expect(yearArt(2030, 'x').match(/class="year/g)?.length).toBe(4)
})

test('картинки помещаются в пределы приложения, все метки заполнены, цвета рисуются', () => {
  for (const theme of Object.values(THEMES)) {
    const svg = paint(theme.scene, { mood: 'busy', since: 1000, laps: 0 }, 0, 1_798_160_000_000, 'ru')
    expect(svg.length < 110000).toBe(true)
    expect(/@[a-z]+@/.test(svg)).toBe(false)
    expect(/<image|\/\*|https?:\/\/(?!www\.w3\.org)/.test(svg)).toBe(false)
    expect(theme.problems.filter(line => line.startsWith('Desktop won')).length).toBe(0)
  }
})

test('в полночь табличка в открытом чате меняется сама', async ($, on) => {
  const clock = mock.clock(on, { now: new Date(2026, 11, 31, 23, 58).getTime() })
  app(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...backdrop('new-year-night'), surface: 'desktop' })
  const text = async () => String((await ui.find({ type: 'Svg' }))?.props.source)
  expect(await text()).toMatch(/остался 1 день/)
  await clock.advance(3 * 60_000)
  expect(await text()).toMatch(/С Новым годом!/)
  await ui.unmount()
})
