
import React, { useState, useEffect, useRef } from 'react';
import { Mic, MicOff, Send, Volume2, VolumeX, Heart, Loader2, LogOut, User } from 'lucide-react';

const ChillMentalHealthBot = () => {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isSignUp, setIsSignUp] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);
  const [authForm, setAuthForm] = useState({ name: '', email: '', password: '' });
  const [authError, setAuthError] = useState('');
  
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  
  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);

  // Load user session on mount
  useEffect(() => {
    loadUserSession();
  }, []);

  const loadUserSession = async () => {
    try {
      const sessionResult = await window.storage.get('current_user');
      if (sessionResult?.value) {
        const user = JSON.parse(sessionResult.value);
        setCurrentUser(user);
        setIsAuthenticated(true);
        await loadUserMessages(user.email);
      }
    } catch (err) {
      console.log('No active session');
    }
  };

  const loadUserMessages = async (email) => {
    try {
      const messagesResult = await window.storage.get(`messages_${email}`);
      if (messagesResult?.value) {
        setMessages(JSON.parse(messagesResult.value));
      } else {
        // Initialize with welcome message
        const welcomeMsg = [
          { role: 'assistant', content: `Hi there, I'm Chill 💙 I'm here to listen and support you. How are you feeling today?` }
        ];
        setMessages(welcomeMsg);
        await window.storage.set(`messages_${email}`, JSON.stringify(welcomeMsg));
      }
    } catch (err) {
      const welcomeMsg = [
        { role: 'assistant', content: `Hi there, I'm Chill 💙 I'm here to listen and support you. How are you feeling today?` }
      ];
      setMessages(welcomeMsg);
    }
  };

  const saveMessages = async (newMessages) => {
    if (currentUser) {
      try {
        await window.storage.set(`messages_${currentUser.email}`, JSON.stringify(newMessages));
      } catch (err) {
        console.error('Failed to save messages:', err);
      }
    }
  };

  const handleSignUp = async (e) => {
    e.preventDefault();
    setAuthError('');

    if (!authForm.name || !authForm.email || !authForm.password) {
      setAuthError('Please fill in all fields');
      return;
    }

    if (authForm.password.length < 6) {
      setAuthError('Password must be at least 6 characters');
      return;
    }

    try {
      // Check if user already exists
      const existingUser = await window.storage.get(`user_${authForm.email}`);
      if (existingUser) {
        setAuthError('Email already registered. Please sign in.');
        return;
      }

      const user = {
        name: authForm.name,
        email: authForm.email,
        password: authForm.password, // In production, this should be hashed
        createdAt: new Date().toISOString()
      };

      await window.storage.set(`user_${authForm.email}`, JSON.stringify(user));
      await window.storage.set('current_user', JSON.stringify(user));
      
      setCurrentUser(user);
      setIsAuthenticated(true);
      await loadUserMessages(user.email);
      setAuthForm({ name: '', email: '', password: '' });
    } catch (err) {
      setAuthError('Sign up failed. Please try again.');
    }
  };

  const handleSignIn = async (e) => {
    e.preventDefault();
    setAuthError('');

    if (!authForm.email || !authForm.password) {
      setAuthError('Please enter email and password');
      return;
    }

    try {
      const userResult = await window.storage.get(`user_${authForm.email}`);
      
      if (!userResult) {
        setAuthError('User not found. Please sign up.');
        return;
      }

      const user = JSON.parse(userResult.value);
      
      if (user.password !== authForm.password) {
        setAuthError('Incorrect password');
        return;
      }

      await window.storage.set('current_user', JSON.stringify(user));
      setCurrentUser(user);
      setIsAuthenticated(true);
      await loadUserMessages(user.email);
      setAuthForm({ name: '', email: '', password: '' });
    } catch (err) {
      setAuthError('Sign in failed. Please try again.');
    }
  };

  const handleLogout = async () => {
    try {
      await window.storage.delete('current_user');
    } catch (err) {
      console.error('Logout error:', err);
    }
    setIsAuthenticated(false);
    setCurrentUser(null);
    setMessages([]);
    setAuthForm({ name: '', email: '', password: '' });
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = false;

      recognitionRef.current.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setInput(transcript);
        setIsListening(false);
      };

      recognitionRef.current.onerror = () => {
        setIsListening(false);
      };

      recognitionRef.current.onend = () => {
        setIsListening(false);
      };
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
    };
  }, []);

  const speak = (text) => {
    if (!voiceEnabled || !('speechSynthesis' in window)) return;

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.9;
    utterance.pitch = 1;
    utterance.volume = 1;

    utterance.onstart = () => setIsSpeaking(true);
    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);

    window.speechSynthesis.speak(utterance);
  };

  const stopSpeaking = () => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
    }
  };

  const toggleListening = () => {
    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
    } else {
      try {
        recognitionRef.current?.start();
        setIsListening(true);
      } catch (err) {
        console.error('Speech recognition error:', err);
      }
    }
  };

  const getAIResponse = async (userMessage) => {
    try {
      const response = await fetch('https://api.anthropic.com/v1/messages', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          model: 'claude-sonnet-4-20250514',
          max_tokens: 1000,
          messages: [
            {
              role: 'user',
              content: `You are Chill, a compassionate mental health support chatbot. Your role is to:
- Listen empathetically and validate feelings
- Provide emotional support and comfort
- Suggest healthy coping strategies
- Offer gentle guidance and perspective
- Encourage professional help when appropriate
- Be warm, non-judgmental, and supportive

Keep responses concise (2-4 sentences), warm, and natural. Never diagnose conditions.

User message: ${userMessage}`
            }
          ]
        })
      });

      const data = await response.json();
      return data.content[0].text;
    } catch (err) {
      return "I'm here for you. Sometimes technology has hiccups, but that doesn't change that I care about how you're feeling. Would you like to try sharing again?";
    }
  };

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput('');
    const newMessages = [...messages, { role: 'user', content: userMessage }];
    setMessages(newMessages);
    setIsLoading(true);

    const aiResponse = await getAIResponse(userMessage);
    
    const updatedMessages = [...newMessages, { role: 'assistant', content: aiResponse }];
    setMessages(updatedMessages);
    await saveMessages(updatedMessages);
    setIsLoading(false);

    if (voiceEnabled) {
      speak(aiResponse);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Authentication UI
  if (!isAuthenticated) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50">
        <div className="w-full max-w-md px-6">
          <div className="bg-white rounded-3xl shadow-2xl p-8">
            <div className="flex justify-center mb-6">
              <div className="w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center">
                <Heart className="w-8 h-8 text-white" fill="currentColor" />
              </div>
            </div>
            
            <h1 className="text-3xl font-bold text-center bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent mb-2">
              Welcome to Chill
            </h1>
            <p className="text-center text-gray-600 mb-8">
              Your safe space for mental health support
            </p>

            <form onSubmit={isSignUp ? handleSignUp : handleSignIn} className="space-y-4">
              {isSignUp && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Name
                  </label>
                  <input
                    type="text"
                    value={authForm.name}
                    onChange={(e) => setAuthForm({...authForm, name: e.target.value})}
                    className="w-full px-4 py-3 border-2 border-purple-200 rounded-xl focus:outline-none focus:border-purple-400"
                    placeholder="Enter your name"
                  />
                </div>
              )}
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Email
                </label>
                <input
                  type="email"
                  value={authForm.email}
                  onChange={(e) => setAuthForm({...authForm, email: e.target.value})}
                  className="w-full px-4 py-3 border-2 border-purple-200 rounded-xl focus:outline-none focus:border-purple-400"
                  placeholder="Enter your email"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Password
                </label>
                <input
                  type="password"
                  value={authForm.password}
                  onChange={(e) => setAuthForm({...authForm, password: e.target.value})}
                  className="w-full px-4 py-3 border-2 border-purple-200 rounded-xl focus:outline-none focus:border-purple-400"
                  placeholder="Enter your password"
                />
              </div>

              {authError && (
                <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-xl text-sm">
                  {authError}
                </div>
              )}

              <button
                type="submit"
                className="w-full bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 text-white font-semibold py-3 rounded-xl transition-all"
              >
                {isSignUp ? 'Sign Up' : 'Sign In'}
              </button>
            </form>

            <div className="mt-6 text-center">
              <button
                onClick={() => {
                  setIsSignUp(!isSignUp);
                  setAuthError('');
                }}
                className="text-purple-600 hover:text-purple-700 text-sm font-medium"
              >
                {isSignUp ? 'Already have an account? Sign In' : "Don't have an account? Sign Up"}
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Main Chat UI
  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50">
      <div className="bg-white shadow-lg border-b border-purple-100">
        <div className="max-w-4xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center">
              <Heart className="w-6 h-6 text-white" fill="currentColor" />
            </div>
            <div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                Chill
              </h1>
              <p className="text-sm text-gray-500">Welcome, {currentUser?.name}</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => {
                setVoiceEnabled(!voiceEnabled);
                if (voiceEnabled) stopSpeaking();
              }}
              className="p-2 rounded-full hover:bg-purple-50 transition-colors"
            >
              {voiceEnabled ? (
                <Volume2 className="w-6 h-6 text-purple-600" />
              ) : (
                <VolumeX className="w-6 h-6 text-gray-400" />
              )}
            </button>
            <button
              onClick={handleLogout}
              className="p-2 rounded-full hover:bg-purple-50 transition-colors text-gray-600 hover:text-purple-600"
              title="Logout"
            >
              <LogOut className="w-6 h-6" />
            </button>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="max-w-3xl mx-auto space-y-4">
          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-xs md:max-w-md lg:max-w-lg px-4 py-3 rounded-2xl ${
                  msg.role === 'user'
                    ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white'
                    : 'bg-white text-gray-800 shadow-md border border-purple-100'
                }`}
              >
                <p className="text-sm md:text-base leading-relaxed">{msg.content}</p>
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-white px-4 py-3 rounded-2xl shadow-md border border-purple-100">
                <Loader2 className="w-5 h-5 text-purple-500 animate-spin" />
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <div className="bg-white border-t border-purple-100 shadow-lg">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <div className="flex items-end gap-2">
            <button
              onClick={toggleListening}
              disabled={isLoading}
              className={`p-3 rounded-full transition-all ${
                isListening
                  ? 'bg-red-500 hover:bg-red-600 animate-pulse'
                  : 'bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600'
              } text-white disabled:opacity-50 disabled:cursor-not-allowed`}
            >
              {isListening ? (
                <MicOff className="w-5 h-5" />
              ) : (
                <Mic className="w-5 h-5" />
              )}
            </button>
            
            <div className="flex-1 relative">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Share what's on your mind..."
                disabled={isLoading}
                rows={1}
                className="w-full px-4 py-3 pr-12 border-2 border-purple-200 rounded-2xl focus:outline-none focus:border-purple-400 resize-none disabled:bg-gray-50 disabled:cursor-not-allowed"
                style={{ minHeight: '48px', maxHeight: '120px' }}
              />
            </div>

            <button
              onClick={handleSend}
              disabled={!input.trim() || isLoading}
              className="p-3 rounded-full bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 text-white transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
          
          {isListening && (
            <p className="text-sm text-purple-600 mt-2 text-center animate-pulse">
              Listening... speak now
            </p>
          )}
          {isSpeaking && (
            <p className="text-sm text-pink-600 mt-2 text-center">
              Speaking...
            </p>
          )}
        </div>
      </div>
    </div>
  );
};

export default ChillMentalHealthBot;