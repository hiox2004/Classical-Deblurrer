"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Download, SplitSquareHorizontal, Move, Eye, EyeOff } from "lucide-react"

interface ImageComparisonProps {
  originalImage: string
  processedImage: string
}

export function ImageComparison({ originalImage, processedImage }: ImageComparisonProps) {
  const [sliderPosition, setSliderPosition] = useState(50)

  const handleDownload = () => {
    const link = document.createElement("a")
    link.href = processedImage
    link.download = "deblurred-image.png"
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  return (
    <div className="space-y-6">
      <Tabs defaultValue="side-by-side" className="w-full">
        <TabsList className="grid w-full grid-cols-2 bg-muted/30 p-1 rounded-xl border border-border/30">
          <TabsTrigger
            value="side-by-side"
            className="flex items-center gap-2 data-[state=active]:bg-background data-[state=active]:shadow-sm rounded-lg transition-all duration-200"
          >
            <SplitSquareHorizontal className="w-4 h-4" />
            Side by Side
          </TabsTrigger>
          <TabsTrigger
            value="slider"
            className="flex items-center gap-2 data-[state=active]:bg-background data-[state=active]:shadow-sm rounded-lg transition-all duration-200"
          >
            <Move className="w-4 h-4" />
            Interactive Slider
          </TabsTrigger>
        </TabsList>

        <TabsContent value="side-by-side" className="space-y-6 mt-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-3">
              <div className="flex items-center justify-center gap-2 py-2">
                <Eye className="w-4 h-4 text-muted-foreground" />
                <p className="text-sm font-semibold text-muted-foreground">Original</p>
              </div>
              <div className="relative w-full h-72 bg-gradient-to-br from-muted/30 to-muted/10 rounded-xl overflow-hidden border border-border/30 shadow-inner group">
                <img
                  src={originalImage || "/placeholder.svg"}
                  alt="Original image"
                  className="w-full h-full object-contain transition-transform duration-300 group-hover:scale-105"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-black/5 to-transparent pointer-events-none"></div>
              </div>
            </div>
            <div className="space-y-3">
              <div className="flex items-center justify-center gap-2 py-2">
                <EyeOff className="w-4 h-4 text-primary" />
                <p className="text-sm font-semibold text-primary">Enhanced</p>
              </div>
              <div className="relative w-full h-72 bg-gradient-to-br from-primary/5 to-secondary/5 rounded-xl overflow-hidden border border-primary/20 shadow-inner group">
                <img
                  src={processedImage || "/placeholder.svg"}
                  alt="Processed image"
                  className="w-full h-full object-contain transition-transform duration-300 group-hover:scale-105"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-primary/5 to-transparent pointer-events-none"></div>
                <div className="absolute top-3 right-3 px-2 py-1 bg-primary/20 backdrop-blur-sm rounded-full border border-primary/30">
                  <span className="text-xs font-medium text-primary">Enhanced</span>
                </div>
              </div>
            </div>
          </div>
        </TabsContent>

        <TabsContent value="slider" className="space-y-6 mt-6">
          <div className="relative w-full h-96 bg-gradient-to-br from-muted/30 to-muted/10 rounded-xl overflow-hidden border border-border/30 shadow-inner">
            {/* Background (processed) image */}
            <img
              src={processedImage || "/placeholder.svg"}
              alt="Processed image"
              className="absolute inset-0 w-full h-full object-contain"
            />

            {/* Foreground (original) image with clip-path */}
            <img
              src={originalImage || "/placeholder.svg"}
              alt="Original image"
              className="absolute inset-0 w-full h-full object-contain"
              style={{
                clipPath: `inset(0 ${100 - sliderPosition}% 0 0)`,
              }}
            />

            {/* Slider control */}
            <div className="absolute inset-0 flex items-center">
              <div
                className="relative w-full h-full cursor-col-resize"
                onMouseMove={(e) => {
                  if (e.buttons === 1) {
                    const rect = e.currentTarget.getBoundingClientRect()
                    const x = e.clientX - rect.left
                    const percentage = (x / rect.width) * 100
                    setSliderPosition(Math.max(0, Math.min(100, percentage)))
                  }
                }}
                onMouseDown={(e) => {
                  const rect = e.currentTarget.getBoundingClientRect()
                  const x = e.clientX - rect.left
                  const percentage = (x / rect.width) * 100
                  setSliderPosition(Math.max(0, Math.min(100, percentage)))
                }}
              >
                {/* Slider line */}
                <div
                  className="absolute top-0 bottom-0 w-1 bg-gradient-to-b from-primary via-white to-primary shadow-lg"
                  style={{ left: `${sliderPosition}%` }}
                >
                  {/* Slider handle */}
                  <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-10 h-10 bg-white rounded-full shadow-xl border-2 border-primary flex items-center justify-center hover:scale-110 transition-transform duration-200">
                    <Move className="w-4 h-4 text-primary" />
                  </div>
                </div>
              </div>
            </div>

            {/* Enhanced labels */}
            <div className="absolute top-4 left-4 px-3 py-2 bg-black/70 backdrop-blur-sm text-white rounded-lg text-sm font-medium border border-white/20">
              <div className="flex items-center gap-2">
                <Eye className="w-3 h-3" />
                Original
              </div>
            </div>
            <div className="absolute top-4 right-4 px-3 py-2 bg-primary/80 backdrop-blur-sm text-white rounded-lg text-sm font-medium border border-primary/30">
              <div className="flex items-center gap-2">
                <EyeOff className="w-3 h-3" />
                Enhanced
              </div>
            </div>

            {/* Slider position indicator */}
            <div className="absolute bottom-4 left-1/2 transform -translate-x-1/2 px-3 py-1 bg-white/90 backdrop-blur-sm rounded-full text-xs font-medium text-foreground border border-border/30">
              {Math.round(sliderPosition)}% Enhanced
            </div>
          </div>
        </TabsContent>
      </Tabs>

      <Button
        onClick={handleDownload}
        className="w-full h-12 bg-gradient-to-r from-secondary to-secondary/80 hover:from-secondary/90 hover:to-secondary/70 text-white font-semibold shadow-lg hover:shadow-xl transition-all duration-300 border-0"
        size="lg"
      >
        <Download className="w-5 h-5 mr-3" />
        Download Enhanced Image
      </Button>
    </div>
  )
}
