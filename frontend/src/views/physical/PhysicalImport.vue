<template>
  <div class="view-stack">
    <section class="panel">
      <div class="toolbar">
        <el-space wrap>
          <el-button type="primary" :icon="Plus" @click="openRecord()">单条录入</el-button>
          <el-button :icon="Download" @click="downloadTemplate">下载模板</el-button>
          <el-upload :show-file-list="false" :http-request="uploadFile">
            <el-button :icon="Upload">上传预览</el-button>
          </el-upload>
        </el-space>
        <el-button type="success" :disabled="!validPreview.length" @click="commitImport">确认导入 {{ validPreview.length }} 条</el-button>
      </div>
    </section>

    <section class="panel" v-if="previewRows.length">
      <div class="panel-title">
        <h2>导入预览</h2>
        <el-tag>{{ validPreview.length }} 条有效 / {{ previewRows.length }} 条总数</el-tag>
      </div>
      <el-table :data="previewRows" border>
        <el-table-column prop="row_no" label="行号" width="80" />
        <el-table-column prop="player_number" label="球员号码" width="110" />
        <el-table-column prop="date" label="日期" width="120" />
        <el-table-column prop="duration_minutes" label="时长" width="90" />
        <el-table-column prop="rpe" label="RPE" width="80" />
        <el-table-column prop="heart_rate" label="心率" width="90" />
        <el-table-column label="校验" min-width="220">
          <template #default="{ row }">
            <el-tag :type="row.valid ? 'success' : 'danger'">{{ row.valid ? '通过' : row.errors.join('；') }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </section>

    <section class="two-col">
      <div class="panel">
        <div class="panel-title">
          <h2>体能负荷记录</h2>
          <el-button :icon="Refresh" circle @click="loadData" />
        </div>
        <el-table :data="records" height="360" border>
          <el-table-column prop="record_date" label="日期" width="120" />
          <el-table-column prop="player_id" label="球员ID" width="90" />
          <el-table-column prop="duration_minutes" label="时长" width="90" />
          <el-table-column prop="rpe" label="RPE" width="80" />
          <el-table-column prop="training_load" label="训练负荷" width="110" />
          <el-table-column prop="sleep_hours" label="睡眠" width="90" />
          <el-table-column prop="pain_score" label="疼痛" width="90" />
        </el-table>
      </div>
      <div class="panel">
        <div class="panel-title">
          <h2>导入批次</h2>
        </div>
        <el-table :data="batches" height="360" border>
          <el-table-column prop="batch_no" label="批次号" min-width="160" />
          <el-table-column prop="success_count" label="成功" width="80" />
          <el-table-column prop="failed_count" label="失败" width="80" />
          <el-table-column prop="status" label="状态" width="100" />
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button size="small" type="warning" :disabled="row.status === '已回滚'" @click="rollback(row)">回滚</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </section>

    <el-dialog v-model="dialogVisible" title="单条体能录入" width="560px">
      <el-form label-position="top">
        <div class="form-grid">
          <el-form-item label="球员"><el-select v-model="form.player_id"><el-option v-for="player in players" :key="player.id" :label="player.name" :value="player.id" /></el-select></el-form-item>
          <el-form-item label="日期"><el-date-picker v-model="form.record_date" value-format="YYYY-MM-DD" type="date" /></el-form-item>
          <el-form-item label="时长(分钟)"><el-input-number v-model="form.duration_minutes" :min="1" :max="240" /></el-form-item>
          <el-form-item label="RPE"><el-input-number v-model="form.rpe" :min="0" :max="10" :step="0.5" /></el-form-item>
          <el-form-item label="心率"><el-input-number v-model="form.heart_rate" :min="40" :max="220" /></el-form-item>
          <el-form-item label="睡眠时长"><el-input-number v-model="form.sleep_hours" :min="0" :max="14" :step="0.5" /></el-form-item>
          <el-form-item label="疼痛评分"><el-input-number v-model="form.pain_score" :min="0" :max="10" :step="0.5" /></el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveRecord">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { Download, Plus, Refresh, Upload } from "@element-plus/icons-vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { computed, onMounted, reactive, ref } from "vue";

import { api } from "../../api/modules";

const records = ref([]);
const batches = ref([]);
const players = ref([]);
const previewRows = ref([]);
const dialogVisible = ref(false);
const form = reactive({});
const validPreview = computed(() => previewRows.value.filter((row) => row.valid));

async function loadData() {
  const [recordRes, batchRes, playerRes] = await Promise.all([
    api.get("/physical-records"),
    api.get("/physical/import-batches"),
    api.get("/players")
  ]);
  records.value = recordRes.data.items;
  batches.value = batchRes.data.items;
  players.value = playerRes.data.items;
}

function downloadTemplate() {
  window.open(api.downloadUrl("/physical/template"), "_blank");
}

async function uploadFile({ file }) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.upload("/physical/import/preview", formData);
  previewRows.value = response.data.items;
}

async function commitImport() {
  const response = await api.post("/physical/import/commit", { rows: validPreview.value });
  ElMessage.success(response.message);
  previewRows.value = [];
  await loadData();
}

function openRecord() {
  Object.keys(form).forEach((key) => delete form[key]);
  Object.assign(form, { player_id: players.value[0]?.id, record_date: "", duration_minutes: 90, rpe: 6, heart_rate: 150, sleep_hours: 7, pain_score: 0 });
  dialogVisible.value = true;
}

async function saveRecord() {
  await api.post("/physical-records", form);
  ElMessage.success("体能记录已保存");
  dialogVisible.value = false;
  loadData();
}

async function rollback(row) {
  await ElMessageBox.confirm(`确定回滚批次 ${row.batch_no}？`, "回滚确认");
  await api.post(`/physical/import-batches/${row.id}/rollback`);
  ElMessage.success("批次已回滚");
  loadData();
}

onMounted(loadData);
</script>
