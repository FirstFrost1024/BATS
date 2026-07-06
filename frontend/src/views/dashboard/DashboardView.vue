<template>
  <div class="view-stack">
    <section class="metric-grid">
      <div class="metric">
        <span>球员总数</span>
        <strong>{{ summary.player_count || 0 }}</strong>
      </div>
      <div class="metric green">
        <span>平均训练质量</span>
        <strong>{{ score(summary.avg_quality) }}</strong>
      </div>
      <div class="metric amber">
        <span>平均体能负荷</span>
        <strong>{{ score(summary.avg_load) }}</strong>
      </div>
      <div class="metric red">
        <span>未处理预警</span>
        <strong>{{ summary.open_alerts || 0 }}</strong>
      </div>
    </section>

    <section class="two-col">
      <div class="panel">
        <div class="panel-title">
          <h2>训练质量趋势</h2>
          <el-button :icon="Refresh" circle @click="loadData" />
        </div>
        <EChart :option="qualityOption" />
      </div>
      <div class="panel">
        <div class="panel-title">
          <h2>体能负荷趋势</h2>
        </div>
        <EChart :option="loadOption" />
      </div>
    </section>

    <section class="two-col">
      <div class="panel">
        <div class="panel-title">
          <h2>技术能力排名</h2>
        </div>
        <el-table :data="dashboard.technical_rank || []" height="280">
          <el-table-column prop="player_name" label="球员" />
          <el-table-column prop="score" label="综合分" />
        </el-table>
      </div>
      <div class="panel">
        <div class="panel-title">
          <h2>近期疲劳状态</h2>
        </div>
        <el-table :data="dashboard.fatigue || []" height="280">
          <el-table-column prop="status_date" label="日期" width="120" />
          <el-table-column prop="player_id" label="球员ID" width="90" />
          <el-table-column prop="level" label="状态" width="90">
            <template #default="{ row }">
              <el-tag :type="fatigueTag(row.level)">{{ row.level }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="advice" label="建议" min-width="220" />
        </el-table>
      </div>
    </section>
  </div>
</template>

<script setup>
import { Refresh } from "@element-plus/icons-vue";
import { computed, onMounted, ref } from "vue";

import { api } from "../../api/modules";
import EChart from "../../components/EChart.vue";
import { fatigueTag, score } from "../../utils/format";

const dashboard = ref({});
const summary = computed(() => dashboard.value.summary || {});

const qualityOption = computed(() => ({
  tooltip: { trigger: "axis" },
  grid: { left: 40, right: 16, top: 24, bottom: 32 },
  xAxis: { type: "category", data: (dashboard.value.quality_trend || []).map((item) => item.date) },
  yAxis: { type: "value", min: 0, max: 100 },
  series: [{ type: "line", smooth: true, areaStyle: {}, data: (dashboard.value.quality_trend || []).map((item) => item.score), color: "#246bfe" }]
}));

const loadOption = computed(() => ({
  tooltip: { trigger: "axis" },
  grid: { left: 44, right: 16, top: 24, bottom: 32 },
  xAxis: { type: "category", data: (dashboard.value.load_trend || []).map((item) => item.date) },
  yAxis: { type: "value" },
  series: [{ type: "bar", data: (dashboard.value.load_trend || []).map((item) => item.load), color: "#0f9f6e" }]
}));

async function loadData() {
  const response = await api.get("/analytics/dashboard");
  dashboard.value = response.data;
}

onMounted(loadData);
</script>
