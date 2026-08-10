"use client"

import { useEffect, useRef, useState } from "react"
import * as d3 from "d3"
import { useTheme } from "next-themes"
import { useTranslations } from "next-intl"

interface RotatingEarthProps {
  width?: number
  height?: number
  className?: string
}

type GeoPoint = [number, number]
type PolygonCoordinates = GeoPoint[][]
type MultiPolygonCoordinates = PolygonCoordinates[]
type LandGeometry =
  | { type: "Polygon"; coordinates: PolygonCoordinates }
  | { type: "MultiPolygon"; coordinates: MultiPolygonCoordinates }
type LandFeature = { type: "Feature"; geometry: LandGeometry }
type LandFeatureCollection = { type: "FeatureCollection"; features: LandFeature[] }

export default function RotatingEarth({ width = 800, height = 600, className = "" }: RotatingEarthProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const { resolvedTheme } = useTheme()
  const t = useTranslations("common")
  const isDark = resolvedTheme === "dark"

  useEffect(() => {
    if (!canvasRef.current) return

    const canvas = canvasRef.current
    const context = canvas.getContext("2d")
    if (!context) return

    // Colors based on theme
    const colors = {
      globeBg: isDark ? "rgba(10, 15, 25, 0.9)" : "rgba(240, 242, 245, 0.9)",
      atmosphere: isDark ? "rgba(61, 154, 139, 0.15)" : "rgba(61, 154, 139, 0.1)",
      baseDot: isDark ? "rgba(255, 255, 255, 0.1)" : "rgba(0, 0, 0, 0.05)",
      northAmerica: isDark ? "rgba(61, 154, 139, 0.82)" : "rgba(61, 154, 139, 0.92)",
      southAmerica: isDark ? "rgba(255, 107, 107, 0.8)" : "rgba(255, 107, 107, 0.9)",
      europe: isDark ? "rgba(78, 205, 196, 0.82)" : "rgba(78, 205, 196, 0.92)",
      africa: isDark ? "rgba(245, 158, 11, 0.8)" : "rgba(245, 158, 11, 0.88)",
      asia: isDark ? "rgba(139, 92, 246, 0.8)" : "rgba(139, 92, 246, 0.9)",
      oceania: isDark ? "rgba(59, 130, 246, 0.8)" : "rgba(59, 130, 246, 0.88)",
      antarctica: isDark ? "rgba(148, 163, 184, 0.7)" : "rgba(148, 163, 184, 0.82)",
      text: isDark ? "#ffffff" : "#000000",
      stroke: isDark ? "rgba(255, 255, 255, 0.1)" : "rgba(0, 0, 0, 0.1)",
      grid: isDark ? "rgba(148, 163, 184, 0.18)" : "rgba(148, 163, 184, 0.22)",
      shadow: isDark ? "rgba(2, 6, 23, 0.35)" : "rgba(148, 163, 184, 0.18)",
    }

    // Set up responsive dimensions
    const containerWidth = Math.min(width, window.innerWidth - 40)
    const containerHeight = Math.min(height, window.innerHeight - 100)
    const radius = Math.min(containerWidth, containerHeight) / 2.15

    const dpr = Math.min(window.devicePixelRatio || 1, 1.5)
    canvas.width = containerWidth * dpr
    canvas.height = containerHeight * dpr
    canvas.style.width = `${containerWidth}px`
    canvas.style.height = `${containerHeight}px`
    context.scale(dpr, dpr)

    // Create projection
    const projection = d3
      .geoOrthographic()
      .scale(radius)
      .translate([containerWidth / 2, containerHeight / 2])
      .clipAngle(90)

    const path = d3.geoPath().projection(projection).context(context)
    const graticule = d3.geoGraticule10()

    const pointInPolygon = (point: GeoPoint, polygon: GeoPoint[]): boolean => {
      const [x, y] = point
      let inside = false
      for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
        const [xi, yi] = polygon[i]
        const [xj, yj] = polygon[j]
        if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside
      }
      return inside
    }

    const pointInFeature = (point: GeoPoint, feature: LandFeature): boolean => {
      const geometry = feature.geometry
      if (geometry.type === "Polygon") {
        const coordinates = geometry.coordinates
        if (!pointInPolygon(point, coordinates[0])) return false
        for (let i = 1; i < coordinates.length; i++) {
          if (pointInPolygon(point, coordinates[i])) return false
        }
        return true
      } else if (geometry.type === "MultiPolygon") {
        for (const polygon of geometry.coordinates) {
          if (pointInPolygon(point, polygon[0])) {
            let inHole = false
            for (let i = 1; i < polygon.length; i++) {
              if (pointInPolygon(point, polygon[i])) { inHole = true; break }
            }
            if (!inHole) return true
          }
        }
      }
      return false
    }

    const generateDotsInPolygon = (feature: LandFeature, dotSpacing = 22) => {
      const dots: GeoPoint[] = []
      const bounds = d3.geoBounds(feature as any)
      const [[minLng, minLat], [maxLng, maxLat]] = bounds
      const stepSize = dotSpacing * 0.08
      for (let lng = minLng; lng <= maxLng; lng += stepSize) {
        for (let lat = minLat; lat <= maxLat; lat += stepSize) {
          const point: GeoPoint = [lng, lat]
          if (pointInFeature(point, feature)) dots.push(point)
        }
      }
      return dots
    }

    interface DotData { lng: number; lat: number; }
    interface Hotspot { lng: number; lat: number; color: string; label: string; value: number; }

    const allDots: DotData[] = [];
    let landFeatures: LandFeatureCollection | null = null;
    let animationFrameId: number | null = null;
    let lastRenderAt = 0;

    const hotspots: Hotspot[] = [
      { lng: -74.006, lat: 40.7128, color: colors.northAmerica, label: "New York", value: 92 },
      { lng: -46.6333, lat: -23.5505, color: colors.southAmerica, label: "Sao Paulo", value: 42 },
      { lng: 2.3522, lat: 48.8566, color: colors.europe, label: "Paris", value: 85 },
      { lng: 31.2357, lat: 30.0444, color: colors.africa, label: "Cairo", value: 58 },
      { lng: 139.6503, lat: 35.6762, color: colors.asia, label: "Tokyo", value: 64 },
      { lng: 151.2093, lat: -33.8688, color: colors.oceania, label: "Sydney", value: 47 },
      { lng: 0, lat: -78.5, color: colors.antarctica, label: "Antarctica", value: 21 },
    ];

    const getDotColor = (lng: number, lat: number) => {
      // North America
      if (lng >= -168 && lng <= -52 && lat >= 12 && lat <= 72) return colors.northAmerica;

      // South America
      if (lng >= -82 && lng <= -34 && lat >= -56 && lat <= 13) return colors.southAmerica;

      // Europe
      if (lng >= -12 && lng <= 45 && lat >= 35 && lat <= 72) return colors.europe;

      // Africa
      if (lng >= -20 && lng <= 52 && lat >= -35 && lat <= 37) return colors.africa;

      // Asia
      if (lng >= 45 && lng <= 180 && lat >= 0 && lat <= 78) return colors.asia;

      // Oceania
      if (lng >= 110 && lng <= 180 && lat >= -50 && lat <= 0) return colors.oceania;

      // Antarctica
      if (lat <= -60) return colors.antarctica;

      return colors.baseDot;
    };

    const isVisible = (lng: number, lat: number) => {
      const p = projection.rotate();
      const r = d3.geoDistance([lng, lat], [-p[0], -p[1]]);
      return r < Math.PI / 2;
    };

    const render = (time = performance.now()) => {
      if (!context) return;
      lastRenderAt = time;
      context.clearRect(0, 0, containerWidth, containerHeight);
      const currentScale = projection.scale();
      const scaleFactor = currentScale / radius;

      const gradient = context.createRadialGradient(
        containerWidth / 2, containerHeight / 2, currentScale * 0.95,
        containerWidth / 2, containerHeight / 2, currentScale * 1.15
      );
      gradient.addColorStop(0, "rgba(61, 154, 139, 0)");
      gradient.addColorStop(1, colors.atmosphere);
      context.fillStyle = gradient;
      context.beginPath();
      context.arc(containerWidth / 2, containerHeight / 2, currentScale * 1.15, 0, 2 * Math.PI);
      context.fill();

      context.beginPath();
      context.arc(containerWidth / 2, containerHeight / 2 + currentScale * 0.08, currentScale * 0.98, 0, 2 * Math.PI);
      context.fillStyle = colors.shadow;
      context.fill();

      context.beginPath();
      context.arc(containerWidth / 2, containerHeight / 2, currentScale, 0, 2 * Math.PI);
      context.fillStyle = colors.globeBg;
      context.fill();
      context.strokeStyle = colors.stroke;
      context.lineWidth = 0.5 * scaleFactor;
      context.stroke();

      if (landFeatures) {
        context.save();
        context.beginPath();
        path({ type: "Sphere" });
        context.clip();

        context.beginPath();
        path(graticule);
        context.strokeStyle = colors.grid;
        context.lineWidth = 0.6 * scaleFactor;
        context.stroke();

        allDots.forEach((dot) => {
          const projected = projection([dot.lng, dot.lat]);
          if (projected && isVisible(dot.lng, dot.lat)) {
            context.beginPath();
            context.arc(projected[0], projected[1], 0.8 * scaleFactor, 0, 2 * Math.PI);
            context.fillStyle = getDotColor(dot.lng, dot.lat);
            context.fill();
          }
        });

        const pulseTime = time * 0.0016;
        hotspots.forEach((spot) => {
          const projected = projection([spot.lng, spot.lat]);
          if (projected && isVisible(spot.lng, spot.lat)) {
            const pulse = (Math.sin(pulseTime) + 1) / 2;
            context.beginPath();
            context.arc(projected[0], projected[1], (2.5 + pulse * 4) * scaleFactor, 0, 2 * Math.PI);
            context.strokeStyle = spot.color;
            context.lineWidth = 1 * scaleFactor;
            context.globalAlpha = 1 - pulse;
            context.stroke();
            context.globalAlpha = 1;

            context.beginPath();
            context.arc(projected[0], projected[1], 3 * scaleFactor, 0, 2 * Math.PI);
            context.fillStyle = spot.color;
            context.fill();

            if (currentScale > radius * 1.8) {
              context.fillStyle = colors.text;
              context.font = `bold ${Math.round(10 * scaleFactor)}px Inter`;
              context.fillText(spot.label, projected[0] + 8 * scaleFactor, projected[1] + 3 * scaleFactor);
            }
          }
        });

        context.restore();
      }
    };

    const loadWorldData = async () => {
      try {
        setIsLoading(true)
        const response = await fetch("https://raw.githubusercontent.com/martynafford/natural-earth-geojson/refs/heads/master/110m/physical/ne_110m_land.json")
        if (!response.ok) throw new Error("Failed to load land data")
        landFeatures = (await response.json()) as LandFeatureCollection
        landFeatures.features.forEach((feature) => {
          const dots = generateDotsInPolygon(feature, 22)
          dots.forEach(([lng, lat]) => allDots.push({ lng, lat }))
        })
        render()
        setIsLoading(false)
      } catch { setError("Failed to load map data"); setIsLoading(false) }
    }

    const rotation = [-15, -10];
    projection.rotate(rotation as [number, number, number]);
    let autoRotate = true;
    const rotationSpeed = 0.18;
    const targetFrameMs = 1000 / 24;

    const queueRender = () => {
      if (animationFrameId !== null) return;
      animationFrameId = window.requestAnimationFrame((frameTime) => {
        animationFrameId = null;
        render(frameTime);
      });
    };

    const rotate = () => {
      const now = performance.now();
      if (autoRotate && now - lastRenderAt >= targetFrameMs) {
        rotation[0] += rotationSpeed;
        projection.rotate(rotation as [number, number, number]);
        queueRender();
      }
    }
    const rotationTimer = d3.timer(rotate)

    const handleMouseDown = (event: MouseEvent) => {
      autoRotate = false; const startX = event.clientX; const startY = event.clientY; const startRotation = [...rotation]
      const handleMouseMove = (moveEvent: MouseEvent) => {
        const sensitivity = 0.25; const dx = moveEvent.clientX - startX; const dy = moveEvent.clientY - startY
        rotation[0] = startRotation[0] + dx * sensitivity; rotation[1] = startRotation[1] - dy * sensitivity
        rotation[1] = Math.max(-90, Math.min(90, rotation[1])); projection.rotate(rotation as [number, number, number]); queueRender()
      }
      const handleMouseUp = () => {
        document.removeEventListener("mousemove", handleMouseMove); document.removeEventListener("mouseup", handleMouseUp)
        setTimeout(() => { autoRotate = true }, 1000)
      }
      document.addEventListener("mousemove", handleMouseMove); document.addEventListener("mouseup", handleMouseUp)
    }

    const handleWheel = (event: WheelEvent) => {
      event.preventDefault(); const scaleFactor = event.deltaY > 0 ? 0.9 : 1.1
      const newRadius = Math.max(radius * 0.5, Math.min(radius * 3, projection.scale() * scaleFactor))
      projection.scale(newRadius); queueRender()
    }

    canvas.addEventListener("mousedown", handleMouseDown); canvas.addEventListener("wheel", handleWheel)
    loadWorldData()
    return () => {
      rotationTimer.stop();
      if (animationFrameId !== null) {
        window.cancelAnimationFrame(animationFrameId);
      }
      canvas.removeEventListener("mousedown", handleMouseDown);
      canvas.removeEventListener("wheel", handleWheel);
    }
  }, [width, height, isDark])

  if (error) {
    return (
      <div className="flex items-center justify-center bg-card rounded-2xl p-8 min-h-[400px]">
        <div className="text-center">
          <p className="text-destructive font-semibold mb-2">{t("error_loading")}</p>
          <p className="text-muted-foreground text-sm">{error}</p>
        </div>
      </div>
    )
  }

  return (
    <div className={`relative w-full flex justify-center items-center ${className}`}>
      {isLoading && (
        <div className="absolute inset-0 flex items-center justify-center z-10 bg-card/20 backdrop-blur-sm rounded-[2rem]">
          <div className="flex flex-col items-center gap-4">
            <div className="size-12 border-4 border-primary border-t-transparent rounded-full animate-spin" />
            <p className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground">{t("mapping_insights")}</p>
          </div>
        </div>
      )}
      <canvas
        ref={canvasRef}
        className="w-full h-auto rounded-2xl cursor-grab active:cursor-grabbing"
        style={{ maxWidth: "100%", height: "auto" }}
      />
    </div>
  )
}
