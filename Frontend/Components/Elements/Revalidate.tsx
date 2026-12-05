"use client";

import { useEffect } from "react";
import Cookies from 'js-cookie'

export default function GlobalApiInterval() {
    useEffect(() => {
        const API_URL = process.env.NEXT_PUBLIC_ROOT_URL;
        const token = Cookies.get('lt')

        const callApi = async () => {
            try {
                const response = await fetch(API_URL + '/auth/revalidate', {
                    method: "GET",
                    headers: {
                        Authorization: `Bearer ${token}`,
                        "Content-Type": "application/json"
                    },
                    cache: "no-store",
                });

                if (!response.ok) {
                    throw new Error(`API failed: ${response.status}`);
                }

                const data = await response.json();
                Cookies.set('lt', data.access_token)
            } catch (error) {
                console.error("API call error:", error);
            }
        };

        // Call every 10 minutes
        const interval = setInterval(callApi, 10 * 60 * 1000);

        return () => clearInterval(interval);
    }, []);

    return null;
}