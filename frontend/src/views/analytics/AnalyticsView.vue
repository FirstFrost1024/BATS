<template>
  <div class="view-stack">
    <section class="toolbar">
      <el-space wrap>
        <el-button :icon="Refresh" @click="loadData">刷新分析</el-button>
        <el-button :icon="Download" @click="exportTraining">导出训练报告</el-button>
        <el-button :icon="Download" @click="exportMatches">导出比赛报告</el-button>
      </el-space>
      <el-button type="primary" :icon="DataAnalysis" @click="recomputeQuality">重算训练质量</el-button>
    </section>

    <section class="two-col">
      <div class="panel">
        <div class="panel-title">
          <h2>跨周期负荷对比</h2>
        </div>
        <EChart :option="comparisonOption" />
      </div>
      <div class="panel">
        <div class="panel-title">
          <h2>训练质量明细</h2>
        </div>
        <el-table :data="qualityRows" height="320" border>
          <el-table-column prop="training_record_id" label="记录ID" width="90" />
          <el-table-column prop="attendance_rate" label="出勤率" width="100" />
          <el-table-column prop="completion_rate" label="完成率" width="100" />
          <el-table-column prop="technical_rate" label="技术达成" width="110" />
          <el-table-column prop="quality_score" label="质量分" width="100" />
        </el-table>
      </div>
    </section>

    <section class="panel">
      <div class="panel-title">
        <h2>预警中心</h2>
        <el-button type="primary" :icon="Plus" @click="openAlert">新增预警</el-button>
      </div>
      <el-table :data="alerts" border>
        <el-table-column prop="alert_type" label="类型" width="120" />
        <el-table-column prop="level" label="等级" width="90">
          <template #default="{ row }"><el-tag :type="row.level === '高' ? 'danger' : 'warning'">{{ row.level }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="message" label="内容" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column label="操作" width="120"><template #default="{ row }"><el-button :icon="Edit" size="small" @click="openAlert(row)" /></template></el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" title="预警维护" width="520px">
      <el-form label-position="top">
        <el-form-item label="类型"><el-input v-model="alertForm.alert_type" /></el-form-item>
        <el-form-item label="等级"><el-select v-model="alertForm.level"><el-option label="高" value="高" /><el-option label="中" value="中" /><el-option label="低" value="低" /></el-select></el-form-item>
        <el-form-item label="内容"><el-input v-model="alertForm.message" type="textarea" /></el-form-item>
        <el-form-item label="状态"><el-select v-model="alertForm.status"><el-option label="未处理" value="未处理" /><el-option label="处理中" value="处理中" /><el-option label="已处理" value="已处理" /></el-select></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveAlert">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { DataAnalysis, Download, Edit, Plus, Refresh } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import { computed, onMounted, reactive, ref } from "vue";

import { api } from "../../api/modules";
import EChart from "../../components/EChart.vue";

const comparison = ref([]);
const qualityRows = ref([]);
const alerts = ref([]);
const dialogVisible = ref(false);
const alertForm = reactive({});

const comparisonOption = computed(() => ({
  tooltip: { trigger: "axis" },
  grid: { left: 44, right: 16, top: 24, bottom: 32 },
  xAxis: { type: "category", data: comparison.value.map((item) => item.period) },
  yAxis: [{ type: "value", name: "负荷" }, { type: "value", name: "变化率" }],
  series: [
    { type: "bar", name: "平均负荷", data: comparison.value.map((item) => item.avg_load), color: "#246bfe" },
    { type: "line", name: "变化率", yAxisIndex: 1, data: comparison.value.map((item) => item.change_rate), color: "#b7791f" }
  ]
}));

async function loadData() {
  const [comparisonRes, qualityRes, alertRes] = await Promise.all([
    api.get("/analytics/comparison"),
    api.get("/analytics/quality"),
    api.get("/alerts")
  ]);
  comparison.value = comparisonRes.data;
  qualityRows.value = qualityRes.data.items;
  alerts.value = alertRes.data.items;
}

async function recomputeQuality() {
  const response = await api.post("/analytics/quality/recompute");
  ElMessage.success(response.message);
  loadData();
}

function exportTraining() {
  window.open(api.downloadUrl("/reports/training.csv"), "_blank");
}

function exportMatches() {
  window.open(api.downloadUrl("/reports/matches.csv"), "_blank");
}

function openAlert(row) {
  Object.keys(alertForm).forEach((key) => delete alertForm[key]);
  Object.assign(alertForm, row || { alert_type: "体能过载", level: "中", message: "", status: "未处理" });
  dialogVisible.value = true;
}

async function saveAlert() {
  if (alertForm.id) await api.put(`/alerts/${alertForm.id}`, alertForm);
  else await api.post("/alerts", alertForm);
  ElMessage.success("预警已保存");
  dialogVisible.value = false;
  loadData();
}

onMounted(loadData);
</script>
