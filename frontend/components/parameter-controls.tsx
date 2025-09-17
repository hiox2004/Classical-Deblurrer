"use client"

import type { BlurType, DeblurParams } from "@/app/page"
import { Label } from "@/components/ui/label"
import { Slider } from "@/components/ui/slider"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Settings, RotateCcw, Zap } from "lucide-react"

interface ParameterControlsProps {
  params: DeblurParams
  onParamsChange: (params: DeblurParams) => void
}

export function ParameterControls({ params, onParamsChange }: ParameterControlsProps) {
  const updateParam = <K extends keyof DeblurParams>(key: K, value: DeblurParams[K]) => {
    onParamsChange({ ...params, [key]: value })
  }

  return (
    <div className="space-y-8">
      <div className="space-y-3">
        <div className="flex items-center gap-2">
          <Settings className="w-4 h-4 text-primary" />
          <Label htmlFor="blur-type" className="text-sm font-semibold text-foreground">
            Blur Type
          </Label>
        </div>
        <Select value={params.blurType} onValueChange={(value: BlurType) => updateParam("blurType", value)}>
          <SelectTrigger className="h-12 bg-gradient-to-r from-background to-muted/30 border-border/50 hover:border-primary/30 transition-all duration-200">
            <SelectValue placeholder="Select blur type" />
          </SelectTrigger>
          <SelectContent className="bg-card/95 backdrop-blur-sm border-border/50">
            <SelectItem value="Auto" className="hover:bg-primary/10">
              <div className="flex items-center gap-2">
                <Zap className="w-4 h-4 text-primary" />
                Auto Detection
              </div>
            </SelectItem>
            <SelectItem value="Gaussian" className="hover:bg-secondary/10">
              <div className="flex items-center gap-2">
                <div className="w-4 h-4 rounded-full bg-secondary/50"></div>
                Gaussian Blur
              </div>
            </SelectItem>
            <SelectItem value="Motion" className="hover:bg-accent/10">
              <div className="flex items-center gap-2">
                <RotateCcw className="w-4 h-4 text-accent" />
                Motion Blur
              </div>
            </SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-4">
        <div className="flex justify-between items-center">
          <Label className="text-sm font-semibold text-foreground flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-primary"></div>
            Iterations
          </Label>
          <div className="px-3 py-1 bg-primary/10 rounded-full border border-primary/20">
            <span className="text-sm font-medium text-primary">{params.iterations}</span>
          </div>
        </div>
        <div className="px-1">
          <Slider
            value={[params.iterations]}
            onValueChange={([value]) => updateParam("iterations", value)}
            min={10}
            max={100}
            step={5}
            className="w-full"
          />
        </div>
        <div className="flex justify-between text-xs text-muted-foreground font-medium">
          <span className="px-2 py-1 bg-muted/50 rounded">10</span>
          <span className="px-2 py-1 bg-muted/50 rounded">100</span>
        </div>
      </div>

      {params.blurType === "Motion" && (
        <div className="space-y-6 animate-in slide-in-from-top-2 duration-300">
          <div className="h-px bg-gradient-to-r from-transparent via-border to-transparent"></div>

          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <Label className="text-sm font-semibold text-foreground flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-accent"></div>
                Motion Length
              </Label>
              <div className="px-3 py-1 bg-accent/10 rounded-full border border-accent/20">
                <span className="text-sm font-medium text-accent">{params.motionLength}px</span>
              </div>
            </div>
            <div className="px-1">
              <Slider
                value={[params.motionLength]}
                onValueChange={([value]) => updateParam("motionLength", value)}
                min={5}
                max={50}
                step={1}
                className="w-full"
              />
            </div>
            <div className="flex justify-between text-xs text-muted-foreground font-medium">
              <span className="px-2 py-1 bg-muted/50 rounded">5px</span>
              <span className="px-2 py-1 bg-muted/50 rounded">50px</span>
            </div>
          </div>

          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <Label className="text-sm font-semibold text-foreground flex items-center gap-2">
                <RotateCcw className="w-3 h-3 text-accent" />
                Motion Angle
              </Label>
              <div className="px-3 py-1 bg-accent/10 rounded-full border border-accent/20">
                <span className="text-sm font-medium text-accent">{params.motionAngle}°</span>
              </div>
            </div>
            <div className="px-1">
              <Slider
                value={[params.motionAngle]}
                onValueChange={([value]) => updateParam("motionAngle", value)}
                min={0}
                max={180}
                step={5}
                className="w-full"
              />
            </div>
            <div className="flex justify-between text-xs text-muted-foreground font-medium">
              <span className="px-2 py-1 bg-muted/50 rounded">0°</span>
              <span className="px-2 py-1 bg-muted/50 rounded">180°</span>
            </div>
          </div>
        </div>
      )}

      {params.blurType === "Gaussian" && (
        <div className="space-y-6 animate-in slide-in-from-top-2 duration-300">
          <div className="h-px bg-gradient-to-r from-transparent via-border to-transparent"></div>

          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <Label className="text-sm font-semibold text-foreground flex items-center gap-2">
                <div className="w-3 h-3 rounded-full bg-gradient-to-r from-secondary to-secondary/50"></div>
                Gaussian Sigma
              </Label>
              <div className="px-3 py-1 bg-secondary/10 rounded-full border border-secondary/20">
                <span className="text-sm font-medium text-secondary">{params.gaussianSigma.toFixed(1)}</span>
              </div>
            </div>
            <div className="px-1">
              <Slider
                value={[params.gaussianSigma]}
                onValueChange={([value]) => updateParam("gaussianSigma", value)}
                min={0.5}
                max={3.0}
                step={0.1}
                className="w-full"
              />
            </div>
            <div className="flex justify-between text-xs text-muted-foreground font-medium">
              <span className="px-2 py-1 bg-muted/50 rounded">0.5</span>
              <span className="px-2 py-1 bg-muted/50 rounded">3.0</span>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
