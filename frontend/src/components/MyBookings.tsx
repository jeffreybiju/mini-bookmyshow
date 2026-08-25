import React, { useEffect, useState } from 'react';
import { Booking } from '../types';
import {
  fetchUserBookings,
  cancelBooking,
} from '../services/api';

export const MyBookings: React.FC = () => {
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);

  const [banner, setBanner] = useState<{
    type: 'error' | 'success';
    msg: string;
  } | null>(null);

  const loadBookings = async () => {
    try {
      setLoading(true);
      setBanner(null);

      const data = await fetchUserBookings();

      setBookings(data);
    } catch (error) {
      console.error('Failed to fetch bookings:', error);

      setBanner({
        type: 'error',
        msg: 'Failed to fetch bookings.',
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBookings();
  }, []);

  const handleCancel = async (
    eventId: string,
    seatNumber: string
  ) => {
    if (
      !window.confirm(
        `Are you sure you want to cancel seat ${seatNumber}?`
      )
    ) {
      return;
    }

    try {
      setBanner(null);

      await cancelBooking(eventId, seatNumber);

      setBanner({
        type: 'success',
        msg: `Seat ${seatNumber} cancelled successfully.`,
      });

      await loadBookings();
    } catch (error) {
      console.error(
        'Failed to cancel booking:',
        error
      );

      setBanner({
        type: 'error',
        msg: 'Failed to cancel booking.',
      });
    }
  };

  return (
    <div className="container">
      <h2>My Bookings</h2>

      {loading && (
        <p style={{ color: '#64748b' }}>
          Loading your bookings...
        </p>
      )}

      {banner && (
        <div className={`alert-banner ${banner.type}`}>
          {banner.msg}
        </div>
      )}

      {!loading && bookings.length === 0 && (
        <p style={{ color: '#64748b' }}>
          You have no bookings.
        </p>
      )}

      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: '16px',
        }}
      >
        {bookings.map((booking) => (
          <div
            key={booking.id}
            style={{
              background: '#ffffff',
              padding: '20px',
              borderRadius: '10px',
              boxShadow:
                '0 2px 4px rgba(0,0,0,0.08)',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <div>
              <h3
                style={{
                  margin: '0 0 8px 0',
                }}
              >
                Booking Confirmed
              </h3>

              <p
                style={{
                  margin: '0 0 6px 0',
                  color: '#4b5563',
                }}
              >
                <strong>Seat:</strong>{' '}
                {booking.seat_number}
              </p>

              <p
                style={{
                  margin: '0 0 6px 0',
                  color: '#4b5563',
                }}
              >
                <strong>Email:</strong>{' '}
                {booking.user_email || 'N/A'}
              </p>

              <p
                style={{
                  margin: 0,
                  color: '#94a3b8',
                  fontSize: '0.85rem',
                }}
              >
                Booking ID: {booking.id}
              </p>
            </div>

            <button
              className="nav-button"
              style={{
                color: '#ef4444',
                borderColor: '#fca5a5',
              }}
              onClick={() =>
                handleCancel(
                  booking.event_id,
                  booking.seat_number
                )
              }
            >
              Cancel Booking
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};