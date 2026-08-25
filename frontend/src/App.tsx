import { useState } from 'react';
import { EventList } from './components/EventList';
import { EventDetail } from './components/EventDetail';
import { MyBookings } from './components/MyBookings';
import { Navbar } from './components/Navbar';
import { AuthProvider, useAuth } from './context/AuthContext';
import { AuthPage } from './pages/AuthPage';

function MainApp() {
  const { user, loading } = useAuth();

  const [view, setView] = useState<'events' | 'my-bookings'>('events');
  const [selectedEventId, setSelectedEventId] = useState<string | null>(null);

  if (loading) {
    return (
      <div
        style={{
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          height: '100vh',
        }}
      >
        <h3>Loading...</h3>
      </div>
    );
  }

  if (!user) {
    return <AuthPage />;
  }

  return (
    <div>
      <Navbar />

      <header className="header">
        <h1>🎟️ Mini-BookMyShow</h1>

        <button
          className="nav-button"
          onClick={() => {
            setSelectedEventId(null);
            setView(view === 'events' ? 'my-bookings' : 'events');
          }}
        >
          {view === 'events' ? 'My Bookings' : 'Browse Events'}
        </button>
      </header>

      <main style={{ marginTop: '20px' }}>
        {view === 'events' && !selectedEventId && (
          <EventList
            onSelectEvent={(id) => setSelectedEventId(id)}
          />
        )}

        {selectedEventId && (
          <EventDetail
            eventId={selectedEventId}
            onBack={() => setSelectedEventId(null)}
          />
        )}

        {view === 'my-bookings' && <MyBookings />}
      </main>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <MainApp />
    </AuthProvider>
  );
}