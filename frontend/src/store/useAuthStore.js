import { create } from "zustand";

const ACCESS_TOKEN_KEY = "careerpilot.accessToken";
const USER_KEY = "careerpilot.user";

function readStoredJson(key) {
  try {
    const value = localStorage.getItem(key);
    return value ? JSON.parse(value) : null;
  } catch {
    return null;
  }
}

export const useAuthStore = create((set) => ({
  accessToken: localStorage.getItem(ACCESS_TOKEN_KEY),
  user: readStoredJson(USER_KEY),
  setAuthenticated: (auth) => {
    const user = { id: auth.id, email: auth.email };
    localStorage.setItem(ACCESS_TOKEN_KEY, auth.access_token);
    localStorage.setItem(USER_KEY, JSON.stringify(user));
    set({ accessToken: auth.access_token, user });
  },
  clearAuthenticated: () => {
    localStorage.removeItem(ACCESS_TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    set({ accessToken: null, user: null });
  },
}));
