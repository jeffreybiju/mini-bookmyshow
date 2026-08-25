export interface Seat {
  seat_number: string;
  is_booked: boolean;
  booked_by_user_id?: string | null;
}

export interface Event {
  id?: string;
  event_id?: string;
  _id?: string;
  title: string;
  total_seats: number;
  available_seats: number;
  seats: Seat[];
  datetime?: string;
  venue?: string;
}

export interface BookingRequest {
  event_id: string;
  seat_number: string;
}

export interface Booking {
  id?: string;
  message?: string;
  event_id: string;
  seat_number: string;
  user_id: string;
  user_email?: string;
  booked_at?: string;
}

export const getEventId = (event: Event): string => {
  return event.event_id || event.id || event._id || '';
};