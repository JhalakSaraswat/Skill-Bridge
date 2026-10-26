import { useEffect, useRef, useState } from 'react'
import { MessageCircle, X, Send, Sparkles, Trash2 } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../api/axios'

const SUGGESTIONS = [
  'What should I learn next?',
  'Why is my match score low?',
  'Which role fits me best?',
]

export default function ChatWidget() {
  const [open, setOpen] = useState(false)
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [sending, setSending] = useState(false)
  const [loaded, setLoaded] = useState(false)
  const endRef = useRef(null)

  useEffect(() => {
    if (open && !loaded) {
      api.get('/students/me/chat/history').then(res => { setMessages(res.data); setLoaded(true) }).catch(() => setLoaded(true))
    }
  }, [open, loaded])

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, sending, open])

  const send = async (text) => {
    const message = (text ?? input).trim()
    if (!message || sending) return
    setInput('')
    setSending(true)
    setMessages(m => [...m, { id: `tmp-${Date.now()}`, role: 'user', content: message }])
    try {
      const res = await api.post('/students/me/chat', { message })
      setMessages(m => [...m.filter(x => !String(x.id).startsWith('tmp-')), res.data.user_message, res.data.assistant_message])
    } catch (err) {
      setMessages(m => m.filter(x => !String(x.id).startsWith('tmp-')))
      toast.error(err.response?.data?.detail?.[0]?.msg || 'Could not reach the assistant.')
    } finally {
      setSending(false)
    }
  }

  const clear = async () => {
    await api.delete('/students/me/chat/history')
    setMessages([])
  }

  return (
    <>
      {open && (
        <section aria-label="AI Career Assistant"
          className="fixed bottom-24 right-4 z-40 flex h-[32rem] max-h-[calc(100vh-8rem)] w-[22rem] max-w-[calc(100vw-2rem)] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-lift fade-up sm:right-6">
          <header className="flex items-center justify-between bg-gradient-to-r from-ink-800 to-brand-700 px-4 py-3 text-white">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-white/15"><Sparkles className="h-4 w-4" /></div>
              <div>
                <p className="text-sm font-bold leading-tight">Career Assistant</p>
                <p className="text-[11px] text-brand-200">Knows your skills & gaps</p>
              </div>
            </div>
            <div className="flex items-center gap-1">
              {messages.length > 0 && <button onClick={clear} aria-label="Clear chat" className="rounded-lg p-1.5 hover:bg-white/10"><Trash2 className="h-4 w-4" /></button>}
              <button onClick={() => setOpen(false)} aria-label="Close chat" className="rounded-lg p-1.5 hover:bg-white/10"><X className="h-4 w-4" /></button>
            </div>
          </header>

          <div className="flex-1 space-y-3 overflow-y-auto bg-slate-50 p-4">
            {messages.length === 0 && (
              <div className="space-y-3 pt-2 text-center">
                <p className="text-sm text-slate-500">Hi! Ask me about your skill gaps, match scores, or what to learn next.</p>
                <div className="flex flex-col gap-2">
                  {SUGGESTIONS.map(s => (
                    <button key={s} onClick={() => send(s)} className="rounded-xl border border-brand-200 bg-white px-3 py-2 text-sm font-medium text-brand-700 transition hover:bg-brand-50">{s}</button>
                  ))}
                </div>
              </div>
            )}
            {messages.map(m => (
              <div key={m.id} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <p className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-3.5 py-2.5 text-sm leading-relaxed ${
                  m.role === 'user' ? 'rounded-br-md bg-brand-600 text-white' : 'rounded-bl-md border border-slate-200 bg-white text-slate-700'}`}>{m.content}</p>
              </div>
            ))}
            {sending && (
              <div className="flex justify-start">
                <div className="flex gap-1 rounded-2xl rounded-bl-md border border-slate-200 bg-white px-4 py-3" aria-label="Assistant is typing">
                  {[0, 1, 2].map(i => <span key={i} className="h-1.5 w-1.5 animate-bounce rounded-full bg-slate-400" style={{ animationDelay: `${i * 120}ms` }} />)}
                </div>
              </div>
            )}
            <div ref={endRef} />
          </div>

          <form onSubmit={e => { e.preventDefault(); send() }} className="flex items-center gap-2 border-t border-slate-200 bg-white p-3">
            <input value={input} onChange={e => setInput(e.target.value)} maxLength={1000} placeholder="Ask about your career…" className="input-field py-2" aria-label="Message" />
            <button disabled={sending || !input.trim()} className="btn-primary h-10 w-10 shrink-0 !p-0" aria-label="Send"><Send className="h-4 w-4" /></button>
          </form>
        </section>
      )}
      <button onClick={() => setOpen(o => !o)} aria-label={open ? 'Close assistant' : 'Open AI career assistant'}
        className="fixed bottom-6 right-4 z-40 flex h-14 w-14 items-center justify-center rounded-full bg-gradient-to-br from-brand-500 to-teal-500 text-white shadow-lift transition hover:scale-105 active:scale-95 sm:right-6">
        {open ? <X className="h-6 w-6" /> : <MessageCircle className="h-6 w-6" />}
      </button>
    </>
  )
}
