import { configureStore, createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import axios from 'axios'

const API_URL = '/api/v1'

// Auth slice
interface AuthState {
  user: any
  token: string | null
  isAuthenticated: boolean
  loading: boolean
}

const initialState: AuthState = {
  user: null,
  token: localStorage.getItem('token'),
  isAuthenticated: !!localStorage.getItem('token'),
  loading: false,
}

export const login = createAsyncThunk('auth/login', async (credentials: { username: string; password: string }) => {
  const response = await axios.post(`${API_URL}/users/login/`, credentials)
  localStorage.setItem('token', response.data.tokens.access)
  localStorage.setItem('refresh_token', response.data.tokens.refresh)
  return response.data
})

export const register = createAsyncThunk('auth/register', async (data: { username: string; email: string; password: string }) => {
  const response = await axios.post(`${API_URL}/users/register/`, data)
  localStorage.setItem('token', response.data.tokens.access)
  localStorage.setItem('refresh_token', response.data.tokens.refresh)
  return response.data
})

export const fetchProfile = createAsyncThunk('auth/profile', async () => {
  const token = localStorage.getItem('token')
  const response = await axios.get(`${API_URL}/users/me/`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  return response.data
})

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    logout(state) {
      state.user = null
      state.token = null
      state.isAuthenticated = false
      localStorage.removeItem('token')
      localStorage.removeItem('refresh_token')
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(login.fulfilled, (state, action) => {
        state.user = action.payload.user
        state.token = action.payload.tokens.access
        state.isAuthenticated = true
      })
      .addCase(register.fulfilled, (state, action) => {
        state.user = action.payload.user
        state.token = action.payload.tokens.access
        state.isAuthenticated = true
      })
      .addCase(fetchProfile.fulfilled, (state, action) => {
        state.user = action.payload
      })
  },
})

export const { logout } = authSlice.actions

// Chat slice
interface ChatState {
  conversations: any[]
  currentConversation: any
  messages: any[]
  loading: boolean
}

const chatInitialState: ChatState = {
  conversations: [],
  currentConversation: null,
  messages: [],
  loading: false,
}

export const fetchConversations = createAsyncThunk('chat/conversations', async () => {
  const token = localStorage.getItem('token')
  const response = await axios.get(`${API_URL}/ai/conversations/`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  return response.data.results || response.data
})

export const createConversation = createAsyncThunk('chat/create', async (data: { title: string; model_id?: number }) => {
  const token = localStorage.getItem('token')
  const response = await axios.post(`${API_URL}/ai/conversations/`, data, {
    headers: { Authorization: `Bearer ${token}` },
  })
  return response.data
})

export const sendMessage = createAsyncThunk('chat/send', async (data: { conversation_id: number; content: string; model_id?: number }) => {
  const token = localStorage.getItem('token')
  const response = await axios.post(`${API_URL}/ai/conversations/${data.conversation_id}/send_message/`, {
    content: data.content,
    model_id: data.model_id,
  }, {
    headers: { Authorization: `Bearer ${token}` },
  })
  return response.data
})

const chatSlice = createSlice({
  name: 'chat',
  initialState: chatInitialState,
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchConversations.fulfilled, (state, action) => {
        state.conversations = action.payload
      })
      .addCase(createConversation.fulfilled, (state, action) => {
        state.conversations.unshift(action.payload)
        state.currentConversation = action.payload
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        if (state.currentConversation) {
          state.currentConversation.messages.push(
            { role: 'user', content: action.meta.arg.content },
            { role: 'assistant', content: action.payload.content },
          )
        }
      })
  },
})

export const store = configureStore({
  reducer: {
    auth: authSlice.reducer,
    chat: chatSlice.reducer,
  },
})

export type RootState = ReturnType<typeof store.getState>
export type AppDispatch = typeof store.dispatch
