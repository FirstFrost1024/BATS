import { defineStore } from "pinia";

import { api } from "../api/modules";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    token: localStorage.getItem("bats_token") || "",
    user: JSON.parse(localStorage.getItem("bats_user") || "null"),
    menus: JSON.parse(localStorage.getItem("bats_menus") || "[]")
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token)
  },
  actions: {
    async login(payload) {
      const response = await api.login(payload);
      this.token = response.data.token;
      this.user = response.data.user;
      this.menus = response.data.menus;
      localStorage.setItem("bats_token", this.token);
      localStorage.setItem("bats_user", JSON.stringify(this.user));
      localStorage.setItem("bats_menus", JSON.stringify(this.menus));
    },
    async fetchMe() {
      if (!this.token) return;
      const response = await api.me();
      this.user = response.data.user;
      this.menus = response.data.menus;
      localStorage.setItem("bats_user", JSON.stringify(this.user));
      localStorage.setItem("bats_menus", JSON.stringify(this.menus));
    },
    logout() {
      this.token = "";
      this.user = null;
      this.menus = [];
      localStorage.removeItem("bats_token");
      localStorage.removeItem("bats_user");
      localStorage.removeItem("bats_menus");
    }
  }
});
