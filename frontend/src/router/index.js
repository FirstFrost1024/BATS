import { createRouter, createWebHistory } from "vue-router";

import { useAuthStore } from "../stores/auth";

const routes = [
  {
    path: "/login",
    name: "login",
    component: () => import("../views/auth/LoginView.vue"),
    meta: { public: true }
  },
  {
    path: "/",
    component: () => import("../components/MainLayout.vue"),
    children: [
      { path: "", name: "dashboard", component: () => import("../views/dashboard/DashboardView.vue") },
      { path: "players", name: "players", component: () => import("../views/player/PlayerManagement.vue") },
      { path: "training", name: "training", component: () => import("../views/training/TrainingManagement.vue") },
      { path: "technical", name: "technical", component: () => import("../views/technical/TechnicalManagement.vue") },
      { path: "physical", name: "physical", component: () => import("../views/physical/PhysicalImport.vue") },
      { path: "fatigue", name: "fatigue", component: () => import("../views/fatigue/FatigueManagement.vue") },
      { path: "matches", name: "matches", component: () => import("../views/match/MatchManagement.vue") },
      { path: "analytics", name: "analytics", component: () => import("../views/analytics/AnalyticsView.vue") },
      { path: "system", name: "system", component: () => import("../views/system/SystemManagement.vue") }
    ]
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach(async (to) => {
  const auth = useAuthStore();
  if (to.meta.public) return true;
  if (!auth.isLoggedIn) return "/login";
  if (!auth.user) {
    await auth.fetchMe();
  }
  return true;
});

export default router;
