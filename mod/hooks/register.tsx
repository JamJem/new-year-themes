import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Lang, Stage, ThemeName } from '../types'
import { follow, paint, rest } from './scene'
import { THEMES } from './themes'
import { STYLE } from './themes/theme'
import { LANGS, NAMES, OFF_TITLE, WORDS } from './words'

const COMMAND = 'new-year'
const START: Stage = { mood: 'idle', since: 0, laps: 0 }

const stage = atom({ plugin: 'new-year-themes', key: 'stage' } as const, START)
const origin = atom({ plugin: 'new-year-themes', key: 'origin' } as const, 0)
const chosen = atom({ plugin: 'new-year-themes', key: 'chosen' } as const, 'night')
const lang = atom({ plugin: 'new-year-themes', key: 'lang' } as const, 'en')
const isCardOpen = atom({ plugin: 'new-year-themes', key: 'isCardOpen' } as const, false)

/** Сегодняшняя дата. Меняется в полночь и перерисовывает табличку. */
const today = atom({ plugin: 'new-year-themes', key: 'today' } as const, '')

const CHOICES = ['night', 'day', 'pink', 'off'] as const

/** Через сколько поставить тему ещё раз: к этому времени другие моды уже поставили свой фон. */
const SETTLE_MS = 2000
const MINUTE_MS = 60_000

const titleOf = (name: ThemeName, now: Lang): string => (name === 'off' ? OFF_TITLE[now] : THEMES[name].title[now])

async function putOn($: EngineInterface): Promise<void> {
  const name = await read($, chosen)

  if (name === 'off') {
    return
  }

  const { look } = THEMES[name]

  try {
    await $.theme.set({ ...look, style: STYLE })
  } catch (error) {
    // Старая версия приложения не знает оформления сообщений: ставим цвета и фон.
    $.ui.log(String(error))
    await $.theme.set(look)
  }
}

/** Запоминает выбор для всех чатов и сразу показывает его в этом. */
async function choose($: EngineInterface, name: ThemeName): Promise<void> {
  await update($, chosen, () => name)
  await update($, isCardOpen, () => false)
  await $.store.set('theme', name)
  await (name === 'off' ? $.theme.clear() : putOn($))
}

async function speak($: EngineInterface, to: Lang): Promise<void> {
  await update($, lang, () => to)
  await $.store.set('lang', to)
}

/** Раз в минуту: не наступил ли новый день и не пора ли картинке замереть. */
async function checkTime($: EngineInterface): Promise<void> {
  const now = await $.clock.now()
  const date = new Date(now).toDateString()
  const was = await read($, stage)

  if (rest(was, now) !== was) {
    await update($, stage, current => rest(current, now))
  }

  if ((await read($, today)) !== date) {
    await update($, today, () => date)
  }
}

/** Язык: выбранный раньше, иначе язык системы. */
async function firstLang($: EngineInterface): Promise<Lang> {
  const saved = await $.store.get('lang')

  if (saved === 'ru' || saved === 'en') {
    return saved
  }

  const system = [await $.env.get('LC_ALL'), await $.env.get('LANG'), Intl.DateTimeFormat().resolvedOptions().locale]

  return system.some(name => name?.toLowerCase().startsWith('ru')) ? 'ru' : 'en'
}

export const register: Register = on => {
  let dateTimer: ReturnType<EngineInterface['clock']['every']> | undefined

  on('session.start', async ($, e, next) => {
    const started = await next(e)
    const now = await $.clock.now()
    const speech = await firstLang($)
    const saved = await $.store.get('theme')
    const known = CHOICES.find(name => name === saved)

    await update($, origin, was => (was === 0 ? now : was))
    await update($, lang, () => speech)

    if (known !== undefined) {
      await update($, chosen, () => known)
    }

    await $.command.register({ name: COMMAND, description: WORDS[speech].description })
    await putOn($)
    $.clock.after(SETTLE_MS, () => void putOn($))
    await update($, stage, was => ({ ...was, quietAt: was.quietAt ?? now }))
    await checkTime($)
    dateTimer?.cancel()
    dateTimer = $.clock.every(MINUTE_MS, () => void checkTime($))

    return started
  })

  on('session.state', async ($, e, next) => {
    const now = await $.clock.now()
    await update($, stage, was => follow(was, e.status, now))

    return next(e)
  })

  on('command.run', { command: COMMAND }, async ($, e) => {
    const word = e.args.trim().toLowerCase()
    const words = WORDS[await read($, lang)]

    if (word === '') {
      await update($, isCardOpen, () => true)

      return { text: words.pick }
    }

    const speech = Object.hasOwn(LANGS, word) ? LANGS[word] : undefined

    if (speech !== undefined) {
      await speak($, speech)

      return { text: WORDS[speech].langSet }
    }

    const name = Object.hasOwn(NAMES, word) ? NAMES[word] : undefined

    if (name === undefined) {
      return { text: words.unknown(word) }
    }

    await choose($, name)

    return { text: name === 'off' ? words.off : words.chosen(titleOf(name, await read($, lang))) }
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey || !(await read($, isCardOpen))) {
      return next(e)
    }

    const { Box, Text, Button } = $.ui.resolve(e)
    const Picture = e.surface === 'terminal' ? undefined : $.ui.resolve(e).Svg
    const now = await read($, chosen)
    const speech = await read($, lang)
    const words = WORDS[speech]
    const other = speech === 'ru' ? 'en' : 'ru'

    return (
      <Box flexDirection="column" borderStyle="round" paddingX={1} gap="sm">
        <Text bold>{words.title}</Text>
        <Box flexDirection="row" flexWrap="wrap" gap={1}>
          {CHOICES.map(name => {
            const title = titleOf(name, speech)
            const label = name === now ? `✓ ${title}` : title

            return (
              <Box key={`box-${name}`} flexDirection="column" justifyContent="flex-end" gap="sm">
                {Picture !== undefined && name !== 'off' && <Picture source={THEMES[name].thumb} alt={title} width={132} height={76} />}
                <Button key={name} label={label} onPress={() => choose($, name)}>{label}</Button>
              </Box>
            )
          })}
        </Box>
        <Box flexDirection="row" gap={1}>
          <Button key="lang" label={words.otherLang} onPress={() => speak($, other)}>{words.otherLang}</Button>
          <Button key="close" label={words.close} role="dismiss" onPress={() => update($, isCardOpen, () => false)}>{words.close}</Button>
        </Box>
      </Box>
    )
  })

  on('ui.render', { component: 'Backdrop' }, async ($, e, next) => {
    const theme = Object.values(THEMES).find(one => one.id === e.props.scene)

    if ((e.surface !== 'desktop' && e.surface !== 'mobile') || theme === undefined) {
      return next(e)
    }

    const { Svg } = $.ui.resolve(e)
    // Чтение нужно, чтобы картинка обновилась в полночь.
    await read($, today)
    const now = await $.clock.now()
    const was = await read($, stage)
    const speech = await read($, lang)

    return <Svg source={paint(theme.scene, was, await read($, origin), now, speech)} alt={theme.alt[speech][was.mood]} isInteractive />
  })
}
