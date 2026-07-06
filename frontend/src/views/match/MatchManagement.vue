<template>
  <div class="view-stack">
    <section class="panel">
      <div class="toolbar">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="比赛信息" name="matches" />
          <el-tab-pane label="临场统计" name="stats" />
        </el-tabs>
        <el-button type="primary" :icon="Plus" @click="openDialog()">新增</el-button>
      </div>
    </section>

    <section class="panel" v-if="activeTab === 'matches'">
      <el-table :data="matches" border>
        <el-table-column prop="match_date" label="日期" width="120" />
        <el-table-column prop="opponent" label="对手" />
        <el-table-column prop="match_type" label="类型" width="110" />
        <el-table-column prop="location" label="地点" width="140" />
        <el-table-column label="比分" width="120">
          <template #default="{ row }">{{ row.team_score }} - {{ row.opponent_score }}</template>
        </el-table-column>
        <el-table-column prop="result" label="结果" width="90" />
        <el-table-column label="操作" width="120"><template #default="{ row }"><el-button :icon="Edit" size="small" @click="openDialog(row)" /></template></el-table-column>
      </el-table>
    </section>

    <section class="panel" v-if="activeTab === 'stats'">
      <el-table :data="stats" border>
        <el-table-column prop="match_id" label="比赛ID" width="90" />
        <el-table-column prop="player_id" label="球员ID" width="90" />
        <el-table-column prop="points" label="得分" width="80" />
        <el-table-column prop="rebounds" label="篮板" width="80" />
        <el-table-column prop="assists" label="助攻" width="80" />
        <el-table-column prop="steals" label="抢断" width="80" />
        <el-table-column prop="blocks" label="封盖" width="80" />
        <el-table-column prop="turnovers" label="失误" width="80" />
        <el-table-column prop="minutes" label="分钟" width="90" />
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" title="比赛数据维护" width="600px">
      <el-form label-position="top">
        <div class="form-grid" v-if="activeTab === 'matches'">
          <el-form-item label="球队"><el-select v-model="form.team_id"><el-option v-for="team in teams" :key="team.id" :label="team.name" :value="team.id" /></el-select></el-form-item>
          <el-form-item label="对手"><el-input v-model="form.opponent" /></el-form-item>
          <el-form-item label="日期"><el-date-picker v-model="form.match_date" value-format="YYYY-MM-DD" type="date" /></el-form-item>
          <el-form-item label="类型"><el-input v-model="form.match_type" /></el-form-item>
          <el-form-item label="地点"><el-input v-model="form.location" /></el-form-item>
          <el-form-item label="本队得分"><el-input-number v-model="form.team_score" :min="0" /></el-form-item>
          <el-form-item label="对手得分"><el-input-number v-model="form.opponent_score" :min="0" /></el-form-item>
          <el-form-item label="结果"><el-select v-model="form.result"><el-option label="胜" value="胜" /><el-option label="负" value="负" /><el-option label="平" value="平" /></el-select></el-form-item>
        </div>
        <div class="form-grid" v-if="activeTab === 'stats'">
          <el-form-item label="比赛"><el-select v-model="form.match_id"><el-option v-for="match in matches" :key="match.id" :label="`${match.match_date} vs ${match.opponent}`" :value="match.id" /></el-select></el-form-item>
          <el-form-item label="球员"><el-select v-model="form.player_id"><el-option v-for="player in players" :key="player.id" :label="player.name" :value="player.id" /></el-select></el-form-item>
          <el-form-item label="得分"><el-input-number v-model="form.points" :min="0" /></el-form-item>
          <el-form-item label="篮板"><el-input-number v-model="form.rebounds" :min="0" /></el-form-item>
          <el-form-item label="助攻"><el-input-number v-model="form.assists" :min="0" /></el-form-item>
          <el-form-item label="抢断"><el-input-number v-model="form.steals" :min="0" /></el-form-item>
          <el-form-item label="封盖"><el-input-number v-model="form.blocks" :min="0" /></el-form-item>
          <el-form-item label="失误"><el-input-number v-model="form.turnovers" :min="0" /></el-form-item>
          <el-form-item label="出场分钟"><el-input-number v-model="form.minutes" :min="0" :step="0.5" /></el-form-item>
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
import { onMounted, reactive, ref } from "vue";

import { api } from "../../api/modules";

const activeTab = ref("matches");
const dialogVisible = ref(false);
const matches = ref([]);
const stats = ref([]);
const teams = ref([]);
const players = ref([]);
const form = reactive({});

async function loadAll() {
  const [matchRes, statRes, teamRes, playerRes] = await Promise.all([
    api.get("/matches"),
    api.get("/match-stats"),
    api.get("/teams"),
    api.get("/players")
  ]);
  matches.value = matchRes.data.items;
  stats.value = statRes.data.items;
  teams.value = teamRes.data;
  players.value = playerRes.data.items;
}

function openDialog(row) {
  Object.keys(form).forEach((key) => delete form[key]);
  const defaults = activeTab.value === "matches"
    ? { team_id: teams.value[0]?.id, opponent: "", match_date: "", match_type: "友谊赛", location: "", team_score: 0, opponent_score: 0, result: "胜" }
    : { match_id: matches.value[0]?.id, player_id: players.value[0]?.id, points: 0, rebounds: 0, assists: 0, steals: 0, blocks: 0, turnovers: 0, minutes: 0 };
  Object.assign(form, row || defaults);
  dialogVisible.value = true;
}

async function save() {
  const base = activeTab.value === "matches" ? "/matches" : "/match-stats";
  if (form.id) await api.put(`${base}/${form.id}`, form);
  else await api.post(base, form);
  ElMessage.success("已保存");
  dialogVisible.value = false;
  loadAll();
}

onMounted(loadAll);
</script>
