"use client";

import {
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { useTranslations } from "next-intl";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { TrendingUp } from "lucide-react";

const chartData = [
  { month: "Jan", visibility: 58, previous: 44 },
  { month: "Feb", visibility: 72, previous: 49 },
  { month: "Mar", visibility: 65, previous: 53 },
  { month: "Apr", visibility: 74, previous: 57 },
  { month: "May", visibility: 68, previous: 55 },
  { month: "Jun", visibility: 79, previous: 61 },
  { month: "Jul", visibility: 71, previous: 59 },
  { month: "Aug", visibility: 84, previous: 66 },
  { month: "Sep", visibility: 76, previous: 62 },
  { month: "Oct", visibility: 82, previous: 64 },
  { month: "Nov", visibility: 80, previous: 67 },
  { month: "Dec", visibility: 88, previous: 71 },
];

export default function RadarChartDemo() {
  const tDashboard = useTranslations("dashboard");

  return (
    <Card className="bg-card border-border shadow-sm rounded-2xl overflow-hidden">
      <CardHeader className="items-center pb-4">
        <CardTitle className="flex items-center gap-2">
          {tDashboard("visibility_change_title")}
          <Badge
            variant="outline"
            className="text-primary bg-primary/10 border-none"
          >
            <TrendingUp className="h-4 w-4 mr-1" />
            <span>+12.4%</span>
          </Badge>
        </CardTitle>
        <CardDescription>
          {tDashboard("visibility_change_subtitle")}
        </CardDescription>
      </CardHeader>
      <CardContent className="pb-6">
        <div className="mx-auto h-[290px] w-full max-w-[320px] min-w-0">
          <ResponsiveContainer width="100%" height="100%">
            <RadarChart
              data={chartData}
              outerRadius="76%"
              margin={{ top: 16, right: 28, bottom: 16, left: 28 }}
            >
              <Tooltip
                formatter={(value, name) => [
                  `${value ?? 0}%`,
                  name === "visibility" ? "Visibility" : "Previous",
                ]}
              />
            <PolarAngleAxis dataKey="month" tick={{ fontSize: 12 }} />
            <PolarGrid stroke="hsl(var(--border))" strokeOpacity={0.5} />
            <Radar
              stroke="hsl(var(--primary))"
              dataKey="visibility"
              fill="hsl(var(--primary))"
              fillOpacity={0.2}
            />
            <Radar
              stroke="hsl(var(--accent))"
              dataKey="previous"
              fill="hsl(var(--accent))"
              fillOpacity={0.1}
            />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </CardContent>
    </Card>
  );
}
