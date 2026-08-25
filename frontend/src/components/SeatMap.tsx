import React from 'react';
import { Seat } from '../types';

interface Props {
  seats: Seat[];
  selectedSeatIds: string[];
  onToggleSeat: (seatId: string) => void;
}

export const SeatMap: React.FC<Props> = ({
  seats,
  selectedSeatIds,
  onToggleSeat,
}) => {
  /*
   * Backend now returns:
   *
   * A1, A2, A3...
   * B1, B2, B3...
   *
   * So derive the row from the first character
   * and the seat number from the remaining characters.
   */

  const rows = Array.from(
    new Set(
      seats.map((seat) =>
        seat.seat_number.charAt(0)
      )
    )
  ).sort();

  return (
    <div>
      <div className="screen-indicator">
        STAGE / SCREEN
      </div>

      <div className="seat-grid-container">
        {rows.map((row) => {
          const rowSeats = seats
            .filter(
              (seat) =>
                seat.seat_number.charAt(0) === row
            )
            .sort((a, b) => {
              const aNumber = parseInt(
                a.seat_number.substring(1),
                10
              );

              const bNumber = parseInt(
                b.seat_number.substring(1),
                10
              );

              return aNumber - bNumber;
            });

          return (
            <div
              key={row}
              className="seat-row"
            >
              <span className="row-label">
                {row}
              </span>

              {rowSeats.map((seat) => {
                const isBooked = seat.is_booked;

                const isSelected =
                  selectedSeatIds.includes(
                    seat.seat_number
                  );

                let seatClass =
                  'seat-btn available';

                if (isBooked) {
                  seatClass = 'seat-btn booked';
                } else if (isSelected) {
                  seatClass = 'seat-btn selected';
                }

                return (
                  <button
                    key={seat.seat_number}
                    type="button"
                    className={seatClass}
                    disabled={isBooked}
                    onClick={() =>
                      onToggleSeat(
                        seat.seat_number
                      )
                    }
                  >
                    {seat.seat_number}
                  </button>
                );
              })}
            </div>
          );
        })}
      </div>

      <div className="seat-legend">
        <div className="legend-item">
          <div
            className="legend-box"
            style={{
              background: '#22c55e',
            }}
          />
          Available
        </div>

        <div className="legend-item">
          <div
            className="legend-box"
            style={{
              background: '#2563eb',
            }}
          />
          Selected
        </div>

        <div className="legend-item">
          <div
            className="legend-box"
            style={{
              background: '#ef4444',
            }}
          />
          Booked
        </div>
      </div>
    </div>
  );
};