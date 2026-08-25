import React, { useEffect, useState } from 'react';
import { Event } from '../types';
import { fetchEvents } from '../services/api';

interface Props {
  onSelectEvent: (eventId: string) => void;
}

export const EventList: React.FC<Props> = ({ onSelectEvent }) => {
  const [events, setEvents] = useState<Event[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchEvents()
      .then((data) => {
        setEvents(data);
        setLoading(false);
      })
      .catch(() => {
        setError('Failed to fetch events from backend.');
        setLoading(false);
      });
  }, []);

  if (loading) {
    return <div className="container">Loading events...</div>;
  }

  if (error) {
    return (
      <div className="container" style={{ color: 'red' }}>
        {error}
      </div>
    );
  }

  return (
    <div className="container">
      <h2>Upcoming Events</h2>

      <div className="event-grid">
        {events.map((event) => {
          const eventId = event.id || event.event_id || event._id || '';

          const availableSeats = event.seats.filter(
            (seat) => !seat.is_booked
          ).length;

          return (
            <div
              key={eventId}
              className="event-card"
            >
              <div>
                <h3 className="event-title">
                  {event.title}
                </h3>

                <div className="event-info">
                  📍 <strong>Venue:</strong>{' '}
                  {event.venue || 'Not specified'}
                </div>

                <div className="event-info">
                  📅 <strong>Date:</strong>{' '}
                  {event.datetime || 'Not specified'}
                </div>

                <div className="event-info">
                  🎟️ <strong>Available Seats:</strong>{' '}
                  {availableSeats} / {event.seats.length}
                </div>
              </div>

              <button
                className="book-btn"
                onClick={() => {
                  if (eventId) {
                    onSelectEvent(eventId);
                  }
                }}
              >
                View Seats & Book
              </button>
            </div>
          );
        })}
      </div>
    </div>
  );
};