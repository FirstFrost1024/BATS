export function percent(value) {
  return `${Number(value || 0).toFixed(1)}%`;
}

export function score(value) {
  return Number(value || 0).toFixed(1);
}

export function fatigueTag(level) {
  return {
    正常: "success",
    关注: "warning",
    疲劳: "danger",
    高危: "danger"
  }[level] || "info";
}

