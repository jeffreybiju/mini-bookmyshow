import React, {
  useEffect,
  useState,
  useCallback,
} from 'react';

import { Event } from '../types';
import { fetchEventById } from '../services/api';

import { SeatMap } from './SeatMap';
import { BookingModal } from './BookingModal';

interface Props {
  eventId: string;
  onBack: () => void;
}

export const EventDetail: React.FC<Props> = ({
  eventId,
  onBack,
}) => {
  const [event, setEvent] =
    useState<Event | null>(null);

  const [selectedSeatIds, setSelectedSeatIds] =
    useState<string[]>([]);

  const [isModalOpen, setIsModalOpen] =
    useState(false);

  const [errorBanner, setErrorBanner] =
    useState('');

  const [successBanner, setSuccessBanner] =
    useState('');

  const loadEvent = useCallback(() => {
    fetchEventById(eventId)
      .then((data) => {
        setEvent(data);
      })
      .catch(() => {
        setErrorBanner(
          'Failed to load event details.'
        );
      });
  }, [eventId]);

  useEffect(() => {
    loadEvent();
  }, [loadEvent]);

  const handleToggleSeat = (
    seatId: string
  ) => {
    setErrorBanner('');
    setSuccessBanner('');

    setSelectedSeatIds((previous) =>
      previous.includes(seatId)
        ? previous.filter(
            (id) => id !== seatId
          )
        : [...previous, seatId]
    );
  };

  const handleBookingSuccess = () => {
    setIsModalOpen(false);
    setSelectedSeatIds([]);

    setSuccessBanner(
      '🎉 Booking confirmed successfully!'
    );

    loadEvent();
  };

  const handleBookingConflict = (
    message: string
  ) => {
    setIsModalOpen(false);
    setSelectedSeatIds([]);

    setErrorBanner(
      `⚠️ ${message}`
    );

    loadEvent();
  };

  if (!event) {
    return (
      <div className="container">
        Loading event details...
      </div>
    );
  }

  const selectedSeats = event.seats.filter(
    (seat) =>
      selectedSeatIds.includes(
        seat.seat_number
      )
  );

  const availableSeats =
    event.seats.filter(
      (seat) => !seat.is_booked
    ).length;

  return (
    <div className="container">

      <button
        className="nav-button"
        style={{
          color: '#1f2937',
          borderColor: '#cbd5e1',
          marginBottom: '20px',
        }}
        onClick={onBack}
      >
        ← Back to Events
      </button>

      <div
        style={{
          background: '#ffffff',
          padding: '24px',
          borderRadius: '12px',
          boxShadow:
            '0 4px 6px -1px rgba(0,0,0,0.1)',
        }}
      >

        <h2>{event.title}</h2>

        <p
          style={{
            color: '#4b5563',
          }}
        >
          📍 {event.venue || 'Not specified'}{' '}
          | 📅 {event.datetime || 'Not specified'}
        </p>

        <p>
          🎟️ Available Seats:{' '}
          <strong>
            {availableSeats} / {event.seats.length}
          </strong>
        </p>

        {errorBanner && (
          <div className="alert-banner error">
            {errorBanner}
          </div>
        )}

        {successBanner && (
          <div className="alert-banner success">
            {successBanner}
          </div>
        )}

        <SeatMap
          seats={event.seats}
          selectedSeatIds={selectedSeatIds}
          onToggleSeat={handleToggleSeat}
        />

        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginTop: '24px',
            paddingTop: '16px',
            borderTop:
              '1px solid #e2e8f0',
          }}
        >

          <div>
            <strong>
              Selected Seats:
            </strong>{' '}

            {selectedSeatIds.length > 0
              ? selectedSeatIds.join(', ')
              : 'None'}
          </div>

          <button
            className="book-btn"
            style={{
              width: 'auto',
            }}
            disabled={
              selectedSeatIds.length === 0
            }
            onClick={() =>
              setIsModalOpen(true)
            }
          >
            Book Selected Seats (
            {selectedSeatIds.length}
            )
          </button>

        </div>
      </div>

      {isModalOpen && (
        <BookingModal
          eventId={event.id || event.event_id || event._id || ''}
          selectedSeats={selectedSeats}
          onClose={() =>
            setIsModalOpen(false)
          }
          onSuccess={
            handleBookingSuccess
          }
          onConflict={
            handleBookingConflict
          }
        />
      )}

    </div>
  );
};