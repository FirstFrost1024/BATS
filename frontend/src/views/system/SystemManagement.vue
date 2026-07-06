<template>
  <div class="view-stack">
    <section class="panel">
      <div class="toolbar">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="用户权限" name="users" />
          <el-tab-pane label="操作日志" name="logs" />
        </el-tabs>
        <el-button v-if="activeTab === 'users'" type="primary" :icon="Plus" @click="openUser()">新增用户</el-button>
      </div>
    </section>

    <section class="panel" v-if="activeTab === 'users'">
      <el-table :data="users" border>
        <el-table-column prop="username" label="账号" />
        <el-table-column prop="name" label="姓名" />
        <el-table-column prop="role" label="角色" width="120" />
        <el-table-column prop="team_id" label="球队ID" width="100" />
        <el-table-column prop="player_id" label="球员ID" width="100" />
        <el-table-column prop="is_active" label="启用" width="90">
          <template #default="{ row }"><el-tag :type="row.is_active ? 'success' : 'info'">{{ row.is_active ? "是" : "否" }}</el-tag></template>
        </el-table-column>
        <el-table-column label="操作" width="120"><template #default="{ row }"><el-button :icon="Edit" size="small" @click="openUser(row)" /></template></el-table-column>
      </el-table>
    </section>

    <section class="panel" v-if="activeTab === 'logs'">
      <el-table :data="logs" border>
        <el-table-column prop="created_at" label="时间" width="180" />
        <el-table-column prop="user_id" label="用户ID" width="90" />
        <el-table-column prop="action" label="操作" width="140" />
        <el-table-column prop="resource" label="资源" width="140" />
        <el-table-column prop="resource_id" label="资源ID" width="100" />
        <el-table-column prop="detail" label="详情" />
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" title="用户维护" width="560px">
      <el-form label-position="top">
        <div class="form-grid">
          <el-form-item label="账号"><el-input v-model="form.username" :disabled="Boolean(form.id)" /></el-form-item>
          <el-form-item label="姓名"><el-input v-model="form.name" /></el-form-item>
          <el-form-item label="密码"><el-input v-model="form.password" type="password" show-password placeholder="编辑时为空则不修改" /></el-form-item>
          <el-form-item label="角色">
            <el-select v-model="form.role">
              <el-option label="管理员" value="admin" />
              <el-option label="教练" value="coach" />
              <el-option label="球员" value="player" />
            </el-select>
          </el-form-item>
          <el-form-item label="球队"><el-select v-model="form.team_id" clearable><el-option v-for="team in teams" :key="team.id" :label="team.name" :value="team.id" /></el-select></el-form-item>
          <el-form-item label="球员"><el-select v-model="form.player_id" clearable><el-option v-for="player in players" :key="player.id" :label="player.name" :value="player.id" /></el-select></el-form-item>
          <el-form-item label="启用"><el-switch v-model="form.is_active" /></el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveUser">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { Edit, Plus } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import { onMounted, reactive, ref, watch } from "vue";

import { api } from "../../api/modules";

const activeTab = ref("users");
const users = ref([]);
const logs = ref([]);
const teams = ref([]);
const players = ref([]);
const dialogVisible = ref(false);
const form = reactive({});

async function loadData() {
  const [userRes, logRes, teamRes, playerRes] = await Promise.all([
    api.get("/users"),
    api.get("/operation-logs"),
    api.get("/teams"),
    api.get("/players")
  ]);
  users.value = userRes.data.items;
  logs.value = logRes.data.items;
  teams.value = teamRes.data;
  players.value = playerRes.data.items;
}

function openUser(row) {
  Object.keys(form).forEach((key) => delete form[key]);
  Object.assign(form, row || { username: "", name: "", password: "123456", role: "coach", team_id: teams.value[0]?.id, player_id: null, is_active: true });
  dialogVisible.value = true;
}

async function saveUser() {
  if (form.id) await api.put(`/users/${form.id}`, form);
  else await api.post("/users", form);
  ElMessage.success("用户已保存");
  dialogVisible.value = false;
  loadData();
}

watch(activeTab, loadData);
onMounted(loadData);
</script>
