<template>
  <el-container class="app-shell">
    <el-aside class="sidebar" width="232px">
      <div class="brand">
        <div class="brand-mark">B</div>
        <div>
          <strong>BATS</strong>
          <span>训练监控管理</span>
        </div>
      </div>
      <el-menu router :default-active="$route.path" class="nav-menu">
        <el-menu-item v-for="menu in visibleMenus" :key="menu.path" :index="menu.path">
          <el-icon><component :is="menu.icon || 'Menu'" /></el-icon>
          <span>{{ menu.name }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="topbar">
        <div>
          <h1>{{ pageTitle }}</h1>
          <p>{{ today }} · {{ roleLabel }}</p>
        </div>
        <el-space>
          <el-tag effect="plain">{{ auth.user?.name || "未登录" }}</el-tag>
          <el-button :icon="SwitchButton" @click="logout">退出</el-button>
        </el-space>
      </el-header>
      <el-main class="page-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { SwitchButton } from "@element-plus/icons-vue";
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";

import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const route = useRoute();
const router = useRouter();

const fallbackMenus = [
  { path: "/", name: "数据看板", icon: "DataAnalysis" },
  { path: "/players", name: "球队球员", icon: "User" },
  { path: "/training", name: "训练管理", icon: "Calendar" },
  { path: "/technical", name: "技术分级", icon: "TrendCharts" },
  { path: "/physical", name: "体能导入", icon: "Upload" },
  { path: "/fatigue", name: "疲劳标记", icon: "Warning" },
  { path: "/matches", name: "比赛统计", icon: "Trophy" },
  { path: "/analytics", name: "分析报表", icon: "Histogram" },
  { path: "/system", name: "系统管理", icon: "Setting" }
];

const visibleMenus = computed(() => (auth.menus.length ? auth.menus : fallbackMenus));
const pageTitle = computed(() => visibleMenus.value.find((item) => item.path === route.path)?.name || "BATS 工作台");
const today = new Date().toLocaleDateString("zh-CN", { year: "numeric", month: "2-digit", day: "2-digit" });
const roleLabel = computed(() => ({ admin: "管理员", coach: "教练", player: "球员" }[auth.user?.role] || "访客"));

function logout() {
  auth.logout();
  router.push("/login");
}
</script>
