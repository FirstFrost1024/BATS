<template>
  <div class="view-stack">
    <section class="panel">
      <div class="toolbar">
        <el-space wrap>
          <el-select v-model="filters.level" clearable placeholder="疲劳等级" style="width: 140px">
            <el-option v-for="item in levels" :key="item" :label="item" :value="item" />
          </el-select>
          <el-button :icon="Search" @click="loadData">筛选</el-button>
        </el-space>
        <el-button type="primary" :icon="Refresh" @click="autoGenerate">自动生成</el-button>
      </div>
    </section>

    <section class="panel">
      <el-table :data="rows" border>
        <el-table-column prop="status_date" label="日期" width="120" />
        <el-table-column prop="player_id" label="球员ID" width="90" />
        <el-table-column prop="level" label="等级" width="100">
          <template #default="{ row }"><el-tag :type="fatigueTag(row.level)">{{ row.level }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="risk_score" label="风险分" width="100" />
        <el-table-column prop="source" label="来源" width="90" />
        <el-table-column prop="advice" label="建议" min-width="260" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }"><el-button :icon="Edit" size="small" @click="openDialog(row)" /></template>
        </el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" title="手动调整疲劳状态" width="520px">
      <el-form label-position="top">
        <el-form-item label="疲劳等级">
          <el-select v-model="form.level"><el-option v-for="item in levels" :key="item" :label="item" :value="item" /></el-select>
        </el-form-item>
        <el-form-item label="风险分"><el-input-number v-model="form.risk_score" :min="0" :max="100" /></el-form-item>
        <el-form-item label="训练建议"><el-input v-model="form.advice" type="textarea" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { Edit, Refresh, Search } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import { onMounted, reactive, ref } from "vue";

import { api } from "../../api/modules";
import { fatigueTag } from "../../utils/format";

const rows = ref([]);
const dialogVisible = ref(false);
const levels = ["正常", "关注", "疲劳", "高危"];
const filters = reactive({ level: "" });
const form = reactive({});

async function loadData() {
  const response = await api.get("/fatigue-statuses", filters);
  rows.value = response.data.items;
}

async function autoGenerate() {
  const response = await api.post("/fatigue/auto-generate");
  ElMessage.success(response.message);
  loadData();
}

function openDialog(row) {
  Object.keys(form).forEach((key) => delete form[key]);
  Object.assign(form, row);
  dialogVisible.value = true;
}

async function save() {
  await api.put(`/fatigue-statuses/${form.id}`, form);
  ElMessage.success("疲劳状态已更新");
  dialogVisible.value = false;
  loadData();
}

onMounted(loadData);
</script>
