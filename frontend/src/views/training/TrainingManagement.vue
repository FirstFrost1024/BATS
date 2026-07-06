<template>
  <div class="view-stack">
    <section class="panel">
      <div class="toolbar">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="训练周期" name="cycles" />
          <el-tab-pane label="训练计划" name="plans" />
          <el-tab-pane label="训练记录" name="records" />
        </el-tabs>
        <el-button type="primary" :icon="Plus" @click="openDialog()">新增{{ tabLabel }}</el-button>
      </div>
    </section>

    <section class="panel" v-if="activeTab === 'cycles'">
      <el-table :data="cycles" border>
        <el-table-column prop="name" label="周期名称" />
        <el-table-column prop="cycle_type" label="类型" width="90" />
        <el-table-column prop="start_date" label="开始" width="120" />
        <el-table-column prop="end_date" label="结束" width="120" />
        <el-table-column prop="target" label="目标" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }"><el-button :icon="Edit" size="small" @click="openDialog(row)" /></template>
        </el-table-column>
      </el-table>
    </section>

    <section class="panel" v-if="activeTab === 'plans'">
      <el-table :data="plans" border>
        <el-table-column prop="plan_date" label="日期" width="120" />
        <el-table-column prop="title" label="计划标题" />
        <el-table-column prop="training_type" label="类型" width="120" />
        <el-table-column prop="duration_minutes" label="时长" width="90" />
        <el-table-column prop="intensity" label="强度" width="90" />
        <el-table-column prop="completion_status" label="状态" width="110" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }"><el-button :icon="Edit" size="small" @click="openDialog(row)" /></template>
        </el-table-column>
      </el-table>
    </section>

    <section class="panel" v-if="activeTab === 'records'">
      <el-table :data="records" border>
        <el-table-column prop="record_date" label="日期" width="120" />
        <el-table-column prop="attendance_count" label="出勤" width="90" />
        <el-table-column prop="expected_count" label="应到" width="90" />
        <el-table-column prop="completion_rate" label="完成率" width="110" />
        <el-table-column prop="tactical_success_rate" label="战术成功率" width="130" />
        <el-table-column prop="coach_score" label="教练评分" width="110" />
        <el-table-column prop="summary" label="总结" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }"><el-button :icon="Edit" size="small" @click="openDialog(row)" /></template>
        </el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" :title="`${form.id ? '编辑' : '新增'}${tabLabel}`" width="680px">
      <el-form label-position="top">
        <div class="form-grid" v-if="activeTab === 'cycles'">
          <el-form-item label="球队"><el-select v-model="form.team_id"><el-option v-for="team in teams" :key="team.id" :label="team.name" :value="team.id" /></el-select></el-form-item>
          <el-form-item label="周期名称"><el-input v-model="form.name" /></el-form-item>
          <el-form-item label="周期类型"><el-select v-model="form.cycle_type"><el-option label="周" value="周" /><el-option label="月" value="月" /><el-option label="阶段" value="阶段" /></el-select></el-form-item>
          <el-form-item label="状态"><el-select v-model="form.status"><el-option label="进行中" value="进行中" /><el-option label="已结束" value="已结束" /></el-select></el-form-item>
          <el-form-item label="开始日期"><el-date-picker v-model="form.start_date" value-format="YYYY-MM-DD" type="date" /></el-form-item>
          <el-form-item label="结束日期"><el-date-picker v-model="form.end_date" value-format="YYYY-MM-DD" type="date" /></el-form-item>
          <el-form-item label="目标"><el-input v-model="form.target" /></el-form-item>
        </div>
        <div class="form-grid" v-if="activeTab === 'plans'">
          <el-form-item label="球队"><el-select v-model="form.team_id"><el-option v-for="team in teams" :key="team.id" :label="team.name" :value="team.id" /></el-select></el-form-item>
          <el-form-item label="训练周期"><el-select v-model="form.cycle_id" clearable><el-option v-for="cycle in cycles" :key="cycle.id" :label="cycle.name" :value="cycle.id" /></el-select></el-form-item>
          <el-form-item label="计划标题"><el-input v-model="form.title" /></el-form-item>
          <el-form-item label="日期"><el-date-picker v-model="form.plan_date" value-format="YYYY-MM-DD" type="date" /></el-form-item>
          <el-form-item label="类型"><el-input v-model="form.training_type" /></el-form-item>
          <el-form-item label="强度"><el-select v-model="form.intensity"><el-option label="低" value="低" /><el-option label="中" value="中" /><el-option label="中高" value="中高" /><el-option label="高" value="高" /></el-select></el-form-item>
          <el-form-item label="时长"><el-input-number v-model="form.duration_minutes" :min="15" :max="240" /></el-form-item>
          <el-form-item label="完成状态"><el-select v-model="form.completion_status"><el-option label="未开始" value="未开始" /><el-option label="进行中" value="进行中" /><el-option label="已完成" value="已完成" /></el-select></el-form-item>
          <el-form-item label="内容"><el-input v-model="form.content" type="textarea" /></el-form-item>
          <el-form-item label="目标"><el-input v-model="form.target" type="textarea" /></el-form-item>
        </div>
        <div class="form-grid" v-if="activeTab === 'records'">
          <el-form-item label="球队"><el-select v-model="form.team_id"><el-option v-for="team in teams" :key="team.id" :label="team.name" :value="team.id" /></el-select></el-form-item>
          <el-form-item label="训练计划"><el-select v-model="form.plan_id" clearable><el-option v-for="plan in plans" :key="plan.id" :label="plan.title" :value="plan.id" /></el-select></el-form-item>
          <el-form-item label="日期"><el-date-picker v-model="form.record_date" value-format="YYYY-MM-DD" type="date" /></el-form-item>
          <el-form-item label="出勤人数"><el-input-number v-model="form.attendance_count" :min="0" /></el-form-item>
          <el-form-item label="应到人数"><el-input-number v-model="form.expected_count" :min="0" /></el-form-item>
          <el-form-item label="完成率"><el-input-number v-model="form.completion_rate" :min="0" :max="100" /></el-form-item>
          <el-form-item label="战术成功率"><el-input-number v-model="form.tactical_success_rate" :min="0" :max="100" /></el-form-item>
          <el-form-item label="教练评分"><el-input-number v-model="form.coach_score" :min="0" :max="10" :step="0.1" /></el-form-item>
          <el-form-item label="总结"><el-input v-model="form.summary" type="textarea" /></el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { Edit, Plus } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import { computed, onMounted, reactive, ref, watch } from "vue";

import { api } from "../../api/modules";

const activeTab = ref("cycles");
const dialogVisible = ref(false);
const teams = ref([]);
const cycles = ref([]);
const plans = ref([]);
const records = ref([]);
const form = reactive({});

const tabLabel = computed(() => ({ cycles: "训练周期", plans: "训练计划", records: "训练记录" }[activeTab.value]));

async function loadAll() {
  const [teamRes, cycleRes, planRes, recordRes] = await Promise.all([
    api.get("/teams"),
    api.get("/training-cycles"),
    api.get("/training-plans"),
    api.get("/training-records")
  ]);
  teams.value = teamRes.data;
  cycles.value = cycleRes.data.items;
  plans.value = planRes.data.items;
  records.value = recordRes.data.items;
}

function defaultForm() {
  const teamId = teams.value[0]?.id || null;
  if (activeTab.value === "cycles") return { team_id: teamId, name: "", cycle_type: "周", start_date: "", end_date: "", target: "", status: "进行中" };
  if (activeTab.value === "plans") return { team_id: teamId, cycle_id: cycles.value[0]?.id, title: "", plan_date: "", training_type: "综合训练", duration_minutes: 90, intensity: "中", completion_status: "未开始", content: "", target: "" };
  return { team_id: teamId, plan_id: plans.value[0]?.id, record_date: "", attendance_count: 0, expected_count: 0, completion_rate: 0, tactical_success_rate: 0, coach_score: 0, summary: "" };
}

function openDialog(row) {
  Object.keys(form).forEach((key) => delete form[key]);
  Object.assign(form, row || defaultForm());
  dialogVisible.value = true;
}

async function save() {
  const map = {
    cycles: ["/training-cycles", "id"],
    plans: ["/training-plans", "id"],
    records: ["/training-records", "id"]
  };
  const [base] = map[activeTab.value];
  if (form.id) await api.put(`${base}/${form.id}`, form);
  else await api.post(base, form);
  ElMessage.success("已保存");
  dialogVisible.value = false;
  await loadAll();
}

watch(activeTab, () => {
  if (dialogVisible.value) dialogVisible.value = false;
});

onMounted(loadAll);
</script>
