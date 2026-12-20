// 냉장꾸 사진·영수증 인식 서버 (Netlify Function)
// API 키는 Netlify 환경변수 ANTHROPIC_API_KEY에만 둬요. 앱 코드에는 없어요.
// APP_CODE 환경변수를 정하면, 앱에서 같은 코드를 보낸 요청만 받아요(남이 내 키를 못 쓰게).
import Anthropic from '@anthropic-ai/sdk'

const MODEL = 'claude-opus-5-5'
const MAX_IMAGE_B64 = 3_500_000 // 약 2.6MB. 앱이 1600px JPEG로 줄여서 보내요.
const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), { status, headers: { 'content-type': 'application/json; charset=utf-8' } })

export default async (req) => {
  if (req.method !== 'POST') return json({ error: 'method' }, 405)

  const code = process.env.APP_CODE
  if (code && req.headers.get('x-app-code') !== code) return json({ error: 'forbidden' }, 403)
  if (!process.env.ANTHROPIC_API_KEY) return json({ error: 'no_key' }, 500)

  let body
  try { body = await req.json() } catch { return json({ error: 'bad_request' }, 400) }
  const { prompt, image } = body || {}
  if (typeof prompt !== 'string' || prompt.length > 4000) return json({ error: 'bad_request' }, 400)
  if (typeof image !== 'string' || !image || image.length > MAX_IMAGE_B64) return json({ error: 'bad_image' }, 400)

  try {
    const client = new Anthropic()
    const res = await client.messages.create({
      model: MODEL,
      max_tokens: 4000,
      output_config: { effort: 'low' },
      messages: [{
        role: 'user',
        content: [
          { type: 'image', source: { type: 'base64', media_type: 'image/jpeg', data: image } },
          { type: 'text', text: prompt }
        ]
      }]
    })
    if (res.stop_reason === 'refusal') return json({ error: 'refusal' }, 422)
    const text = res.content.filter(b => b.type === 'text').map(b => b.text).join('')
    return json({ text })
  } catch (e) {
    const status = e?.status === 429 ? 429 : 502
    return json({ error: status === 429 ? 'rate_limited' : 'upstream' }, status)
  }
}

export const config = { path: '/api/vision' }
