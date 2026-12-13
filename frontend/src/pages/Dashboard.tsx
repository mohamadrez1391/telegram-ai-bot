import { useEffect } from 'react'
import { useSelector, useDispatch } from 'react-redux'
import { useNavigate } from 'react-router-dom'
import { RootState, fetchProfile, fetchConversations, logout } from '../store'

export default function Dashboard() {
  const dispatch = useDispatch()
  const navigate = useNavigate()
  const { user } = useSelector((state: RootState) => state.auth)
  const { conversations } = useSelector((state: RootState) => state.chat)

  useEffect(() => {
    dispatch(fetchProfile() as any)
    dispatch(fetchConversations() as any)
  }, [dispatch])

  const features = [
    { name: 'Chat with AI', icon: '💬', path: '/chat', desc: 'Talk to GPT-4, Claude, Gemini and more' },
    { name: 'Novel Writer', icon: '📝', path: '#', desc: 'Write novels with AI assistance' },
    { name: 'Downloader', icon: '📥', path: '#', desc: 'Download from YouTube, Instagram, TikTok' },
    { name: 'Image Generation', icon: '🎨', path: '#', desc: 'Create images with DALL-E, SDXL' },
    { name: 'Text to Speech', icon: '🔊', path: '#', desc: 'Multiple voices and languages' },
    { name: 'Speech to Text', icon: '🎤', path: '#', desc: 'Transcribe audio with Whisper' },
    { name: 'Translation', icon: '🌐', path: '#', desc: '100+ languages supported' },
    { name: 'OCR', icon: '📋', path: '#', desc: 'Extract text from images' },
    { name: 'PDF Tools', icon: '📄', path: '#', desc: 'Create, extract, summarize PDFs' },
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-xl font-bold text-gray-800">Telegram AI Bot</h1>
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-600">
              💰 {user?.credits || 0} credits
            </span>
            <span className="text-sm text-gray-600">
              👤 {user?.username}
            </span>
            <button
              onClick={() => { dispatch(logout()); navigate('/') }}
              className="text-sm text-red-600 hover:text-red-800"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature) => (
            <div
              key={feature.name}
              onClick={() => feature.path !== '#' && navigate(feature.path)}
              className={`bg-white rounded-xl p-6 shadow-sm border hover:shadow-md transition cursor-pointer ${
                feature.path !== '#' ? 'hover:border-blue-300' : 'opacity-75'
              }`}
            >
              <div className="text-3xl mb-3">{feature.icon}</div>
              <h3 className="text-lg font-semibold text-gray-800">{feature.name}</h3>
              <p className="text-sm text-gray-500 mt-1">{feature.desc}</p>
            </div>
          ))}
        </div>

        {conversations.length > 0 && (
          <div className="mt-8">
            <h2 className="text-lg font-semibold text-gray-800 mb-4">Recent Conversations</h2>
            <div className="space-y-2">
              {conversations.slice(0, 5).map((conv: any) => (
                <div
                  key={conv.id}
                  onClick={() => navigate(`/chat/${conv.id}`)}
                  className="bg-white rounded-lg p-4 shadow-sm border hover:border-blue-300 cursor-pointer"
                >
                  <h3 className="font-medium text-gray-800">{conv.title}</h3>
                  <p className="text-sm text-gray-500">{conv.last_message || 'No messages yet'}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
