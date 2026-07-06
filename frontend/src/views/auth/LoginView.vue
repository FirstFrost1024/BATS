<template>
  <main class="login-page">
    <section class="login-box">
      <h1>BATS 训练监控管理</h1>
      <p>使用测试账号 admin / coach / player7，密码均为 123456。</p>
      <el-form :model="form" label-position="top" @keyup.enter="submit">
        <el-form-item label="账号">
          <el-input v-model="form.username" :prefix-icon="User" autocomplete="username" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" :prefix-icon="Lock" type="password" show-password autocomplete="current-password" />
        </el-form-item>
        <el-button type="primary" :loading="loading" class="full-button" @click="submit">
          登录系统
        </el-button>
      </el-form>
    </section>
  </main>
</template>

<script setup>
import { Lock, User } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";

import { useAuthStore } from "../../stores/auth";

const router = useRouter();
const auth = useAuthStore();
const loading = ref(false);
const form = reactive({ username: "admin", password: "123456" });

async function submit() {
  loading.value = true;
  try {
    await auth.login(form);
    ElMessage.success("登录成功");
    router.push("/");
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.full-button {
  width: 100%;
}
</style>
