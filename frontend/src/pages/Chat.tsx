import { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useDispatch, useSelector } from 'react-redux'
import { RootState, fetchConversations, createConversation, sendMessage } from '../store'

export default function Chat() {
  const { conversationId } = useParams()
  const navigate = useNavigate()
  const dispatch = useDispatch()
  const { conversations } = useSelector((state: RootState) => state.chat)
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState<any[]>([])
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const currentConversation = conversations.find((c: any) => c.id === Number(conversationId))

  useEffect(() => {
    if (currentConversation?.messages) {
      setMessages(currentConversation.messages)
    }
  }, [currentConversation])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = async () => {
    if (!input.trim()) return

    const userMessage = { role: 'user', content: input }
    setMessages((prev) => [...prev, userMessage])
    setInput('')

    let convId = Number(conversationId)
    if (!convId) {
      const result = await dispatch(createConversation({ title: input.slice(0, 50) }) as any)
      convId = result.payload.id
      navigate(`/chat/${convId}`, { replace: true })
    }

    try {
      const result = await dispatch(sendMessage({
        conversation_id: convId,
        content: input,
      }) as any)
      setMessages((prev) => [...prev, { role: 'assistant', content: result.payload.content }])
    } catch {
      setMessages((prev) => [...prev, { role: 'assistant', content: 'Error sending message' }])
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="h-screen flex flex-col bg-gray-50">
      <header className="bg-white shadow-sm border-b px-4 py-3 flex items-center gap-4">
        <button onClick={() => navigate('/dashboard')} className="text-gray-600 hover:text-gray-800">
          ← Back
        </button>
        <h1 className="text-lg font-semibold">AI Chat</h1>
      </header>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-400 mt-20">
            <p className="text-4xl mb-4">💬</p>
            <p className="text-lg">Start a conversation with AI</p>
          </div>
        )}
        {messages.map((msg: any, i: number) => (
          <div
            key={i}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[70%] rounded-2xl px-4 py-3 ${
                msg.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-white border text-gray-800'
              }`}
            >
              <p className="whitespace-pre-wrap">{msg.content}</p>
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      <div className="border-t bg-white p-4">
        <div className="max-w-3xl mx-auto flex gap-3">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type your message..."
            className="flex-1 px-4 py-3 border rounded-xl resize-none focus:outline-none focus:border-blue-400"
            rows={1}
          />
          <button
            onClick={handleSend}
            className="px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  )
}
