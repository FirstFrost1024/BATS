<template>
  <div class="view-stack">
    <section class="panel">
      <div class="toolbar">
        <el-space wrap>
          <el-input v-model="filters.keyword" clearable placeholder="姓名或号码" :prefix-icon="Search" />
          <el-select v-model="filters.position" clearable placeholder="位置" style="width: 120px">
            <el-option v-for="item in positions" :key="item" :value="item" :label="item" />
          </el-select>
          <el-select v-model="filters.status" clearable placeholder="状态" style="width: 140px">
            <el-option v-for="item in statuses" :key="item" :value="item" :label="item" />
          </el-select>
          <el-button :icon="Search" @click="loadPlayers">查询</el-button>
        </el-space>
        <el-button type="primary" :icon="Plus" @click="openPlayer()">新增球员</el-button>
      </div>
    </section>

    <section class="panel">
      <el-table :data="players" border>
        <el-table-column prop="number" label="号码" width="90" />
        <el-table-column prop="name" label="姓名" />
        <el-table-column prop="position" label="位置" width="90" />
        <el-table-column prop="height_cm" label="身高(cm)" width="110" />
        <el-table-column prop="weight_kg" label="体重(kg)" width="110" />
        <el-table-column prop="status" label="状态" width="110">
          <template #default="{ row }">
            <el-tag :type="row.status === '正常' ? 'success' : 'warning'">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="170" fixed="right">
          <template #default="{ row }">
            <div class="table-actions">
              <el-button :icon="Edit" size="small" @click="openPlayer(row)" />
              <el-button :icon="Delete" size="small" type="danger" @click="removePlayer(row)" />
            </div>
          </template>
        </el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑球员' : '新增球员'" width="560px">
      <el-form label-position="top">
        <div class="form-grid">
          <el-form-item label="姓名"><el-input v-model="form.name" /></el-form-item>
          <el-form-item label="号码"><el-input v-model="form.number" /></el-form-item>
          <el-form-item label="球队"><el-select v-model="form.team_id"><el-option v-for="team in teams" :key="team.id" :label="team.name" :value="team.id" /></el-select></el-form-item>
          <el-form-item label="位置"><el-select v-model="form.position"><el-option v-for="item in positions" :key="item" :label="item" :value="item" /></el-select></el-form-item>
          <el-form-item label="身高(cm)"><el-input-number v-model="form.height_cm" :min="150" :max="230" /></el-form-item>
          <el-form-item label="体重(kg)"><el-input-number v-model="form.weight_kg" :min="50" :max="150" /></el-form-item>
          <el-form-item label="状态"><el-select v-model="form.status"><el-option v-for="item in statuses" :key="item" :label="item" :value="item" /></el-select></el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="savePlayer">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { Delete, Edit, Plus, Search } from "@element-plus/icons-vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { onMounted, reactive, ref } from "vue";

import { api } from "../../api/modules";

const players = ref([]);
const teams = ref([]);
const dialogVisible = ref(false);
const positions = ["PG", "SG", "SF", "PF", "C"];
const statuses = ["正常", "伤病", "恢复中", "暂停训练"];
const filters = reactive({ keyword: "", position: "", status: "" });
const form = reactive({ id: null, team_id: null, name: "", number: "", position: "PG", height_cm: 185, weight_kg: 80, status: "正常" });

async function loadTeams() {
  const response = await api.get("/teams");
  teams.value = response.data;
  if (!form.team_id && teams.value[0]) form.team_id = teams.value[0].id;
}

async function loadPlayers() {
  const response = await api.get("/players", filters);
  players.value = response.data.items;
}

function openPlayer(row) {
  Object.assign(form, row || { id: null, team_id: teams.value[0]?.id, name: "", number: "", position: "PG", height_cm: 185, weight_kg: 80, status: "正常" });
  dialogVisible.value = true;
}

async function savePlayer() {
  if (form.id) await api.put(`/players/${form.id}`, form);
  else await api.post("/players", form);
  ElMessage.success("球员信息已保存");
  dialogVisible.value = false;
  loadPlayers();
}

async function removePlayer(row) {
  await ElMessageBox.confirm(`确定删除球员 ${row.name}？`, "删除确认");
  await api.delete(`/players/${row.id}`);
  ElMessage.success("已删除");
  loadPlayers();
}

onMounted(async () => {
  await loadTeams();
  await loadPlayers();
});
</script>
