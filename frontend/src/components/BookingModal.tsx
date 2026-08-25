import React, { useState } from 'react';
import { Seat } from '../types';
import api from '../services/api';

interface Props {
  eventId: string;
  selectedSeats: Seat[];
  onClose: () => void;
  onSuccess: () => void;
  onConflict: (message: string) => void;
}

export const BookingModal: React.FC<Props> = ({
  eventId,
  selectedSeats,
  onClose,
  onSuccess,
  onConflict,
}) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleBooking = async () => {
    if (!eventId || selectedSeats.length === 0) {
      return;
    }

    setLoading(true);
    setError('');

    try {
      /*
       * The backend accepts one seat per booking request.
       * Reserve each selected seat.
       */
      for (const seat of selectedSeats) {
        await api.post('/api/v1/bookings', {
          event_id: eventId,
          seat_number: seat.seat_number,
        });
      }

      onSuccess();
    } catch (err: any) {
      const message =
        err?.response?.data?.detail ||
        'Failed to process booking. Please try again.';

      setError(message);
      onConflict(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="booking-modal-overlay">
      <div className="booking-modal">
        <h2>Confirm Booking</h2>

        <div className="booking-summary">
          <h3>Selected Seats:</h3>

          <div className="selected-seat-list">
            {selectedSeats.length > 0 ? (
              selectedSeats.map((seat) => (
                <span
                  key={seat.seat_number}
                  className="selected-seat-tag"
                >
                  {seat.seat_number}
                </span>
              ))
            ) : (
              <span>No seats selected</span>
            )}
          </div>
        </div>

        {error && (
          <div className="booking-error">
            {error}
          </div>
        )}

        <div className="booking-actions">
          <button
            type="button"
            onClick={onClose}
            disabled={loading}
            className="cancel-btn"
          >
            Cancel
          </button>

          <button
            type="button"
            onClick={handleBooking}
            disabled={loading || selectedSeats.length === 0}
            className="confirm-btn"
          >
            {loading ? 'Booking...' : 'Confirm & Book'}
          </button>
        </div>
      </div>
    </div>
  );
};