import axios from 'axios';
import { Event, BookingRequest, Booking } from '../types';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ---------------------------------------------------------
// Assignment 6: Automatic Access-Token Refresh
// ---------------------------------------------------------

let isRefreshing = false;

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (
      error.response?.status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      !originalRequest.url?.includes('/auth/login') &&
      !originalRequest.url?.includes('/auth/refresh') &&
      !originalRequest.url?.includes('/auth/me')
    ) {
      originalRequest._retry = true;

      if (!isRefreshing) {
        isRefreshing = true;

        try {
          await api.post('/auth/refresh');

          isRefreshing = false;

          return api(originalRequest);
        } catch (refreshError) {
          isRefreshing = false;
          return Promise.reject(refreshError);
        }
      }
    }

    return Promise.reject(error);
  }
);

// ---------------------------------------------------------
// Events
// ---------------------------------------------------------

export const fetchEvents = async (): Promise<Event[]> => {
  const response = await api.get('/api/v1/bookings/events');
  return response.data;
};

export const fetchEventById = async (
  id: string
): Promise<Event> => {
  const response = await api.get(
    `/api/v1/bookings/events/${id}`
  );

  return response.data;
};

// ---------------------------------------------------------
// Create Booking
// ---------------------------------------------------------

export const createBooking = async (
  payload: BookingRequest
): Promise<Booking> => {
  const response = await api.post(
    '/api/v1/bookings',
    payload
  );

  return response.data;
};

// ---------------------------------------------------------
// Get Current User Bookings
// ---------------------------------------------------------

export const fetchUserBookings = async (): Promise<Booking[]> => {
  const response = await api.get(
    '/api/v1/bookings/user'
  );

  return response.data;
};

// ---------------------------------------------------------
// Cancel Booking
// ---------------------------------------------------------

export const cancelBooking = async (
  eventId: string,
  seatNumber: string
): Promise<any> => {
  const response = await api.post(
    `/api/v1/bookings/${eventId}/cancel/${seatNumber}`
  );

  return response.data;
};

export default api;