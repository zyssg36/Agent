import { defineStore } from "pinia";
import client from "../api/client";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    token: localStorage.getItem("agent_token") || "",
    profile: null
  }),
  actions: {
    async login(username, password) {
      const { data } = await client.post("/auth/login", { username, password });
      this.token = data.access_token;
      localStorage.setItem("agent_token", data.access_token);
      await this.loadProfile();
    },
    async loadProfile() {
      if (!this.token) {
        return;
      }
      const { data } = await client.get("/auth/me");
      this.profile = data;
    },
    logout() {
      this.token = "";
      this.profile = null;
      localStorage.removeItem("agent_token");
    }
  }
});
