type LatencyBadgeProps = {
  value: number
  suffix?: string
}

export function LatencyBadge({ value, suffix = 'ms' }: LatencyBadgeProps) {
  return <span className="latency-badge">{value.toLocaleString('zh-CN')}{suffix}</span>
}
