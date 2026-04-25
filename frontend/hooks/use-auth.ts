"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import type { TokenResponse, User } from "@/types/api";

const TOKEN_KEY = "pharmaflow_token";
const USER_KEY = "pharmaflow_user";

export function useAuth() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const storedUser = window.localStorage.getItem(USER_KEY);
    setUser(storedUser ? JSON.parse(storedUser) : null);
    setReady(true);
  }, []);

  function saveSession(response: TokenResponse) {
    window.localStorage.setItem(TOKEN_KEY, response.access_token);
    window.localStorage.setItem(USER_KEY, JSON.stringify(response.user));
    setUser(response.user);
  }

  function logout() {
    window.localStorage.removeItem(TOKEN_KEY);
    window.localStorage.removeItem(USER_KEY);
    setUser(null);
    router.push("/login");
  }

  return { user, ready, saveSession, logout };
}
