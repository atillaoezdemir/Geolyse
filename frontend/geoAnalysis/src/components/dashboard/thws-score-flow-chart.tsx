"use client";

import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type ScoreFlowItem = {
  label: string;
  score: number;
};

export default function ThwsScoreFlowChart({
  data,
}: {
  data: ScoreFlowItem[];
}) {
  return (
    <div className="h-[320px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 12, right: 12, left: -12, bottom: 0 }}>
          <defs>
            <linearGradient id="thwsScoreFill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="var(--primary)" stopOpacity={0.28} />
              <stop offset="95%" stopColor="var(--primary)" stopOpacity={0.03} />
            </linearGradient>
          </defs>
          <CartesianGrid vertical={false} stroke="var(--border)" strokeDasharray="4 4" />
          <XAxis
            axisLine={false}
            dataKey="label"
            tickLine={false}
            tickMargin={10}
            tick={{ fill: "var(--muted-foreground)", fontSize: 12, fontWeight: 600 }}
          />
          <YAxis
            axisLine={false}
            domain={[60, 75]}
            tickCount={4}
            tickLine={false}
            tickMargin={10}
            tick={{ fill: "var(--muted-foreground)", fontSize: 12, fontWeight: 600 }}
          />
          <Tooltip
            contentStyle={{
              background: "var(--background)",
              border: "1px solid var(--border)",
              borderRadius: "16px",
              boxShadow: "0 12px 32px rgba(15, 23, 42, 0.08)",
            }}
            cursor={{ stroke: "var(--border)", strokeDasharray: "4 4" }}
            formatter={(value) => [`%${value ?? 0}`, "GEO Score"]}
            labelStyle={{ color: "var(--foreground)", fontWeight: 600 }}
          />
          <Area
            activeDot={{ fill: "var(--primary)", r: 5, stroke: "var(--background)", strokeWidth: 2 }}
            dataKey="score"
            fill="url(#thwsScoreFill)"
            stroke="var(--primary)"
            strokeWidth={3}
            type="monotone"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
