"use client"

import { useState, useCallback } from "react"
import { ImageUpload } from "@/components/image-upload"
import { ParameterControls } from "@/components/parameter-controls"
import { ImageComparison } from "@/components/image-comparison"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Loader2, Sparkles, Zap } from "lucide-react"

export type BlurType = "Auto" | "Gaussian" | "Motion"

export interface DeblurParams {
  blurType: BlurType
  iterations: number
  motionLength: number
  motionAngle: number
  gaussianSigma: number
}

export default function ImageDeblurrer() {
  const [selectedImage, setSelectedImage] = useState<File | null>(null)
  const [imagePreview, setImagePreview] = useState<string | null>(null)
  const [processedImage, setProcessedImage] = useState<string | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [params, setParams] = useState<DeblurParams>({
    blurType: "Auto",
    iterations: 30,
    motionLength: 15,
    motionAngle: 0,
    gaussianSigma: 1.0,
  })

  const handleImageSelect = useCallback((file: File) => {
    setSelectedImage(file)
    setProcessedImage(null)
    setError(null)

    const reader = new FileReader()
    reader.onload = (e) => {
      setImagePreview(e.target?.result as string)
    }
    reader.readAsDataURL(file)
  }, [])

  const handleProcess = async () => {
    if (!selectedImage) {
      setError("Please select an image first")
      return
    }

    setIsProcessing(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append("file", selectedImage)
      formData.append("blur_type", params.blurType.toLowerCase())
      formData.append("iterations", String(params.iterations))
      formData.append("motion_length", String(params.motionLength))
      formData.append("motion_angle", String(params.motionAngle))
      formData.append("gaussian_sigma", String(params.gaussianSigma))

      const response = await fetch("http://localhost:8000/deblur/upload", {
        method: "POST",
        body: formData,
      })

      if (!response.ok) {
        const detail = await response.text()
        throw new Error(`Backend error: ${response.status} ${detail}`)
      }

      const data = await response.json()

      if (data.preview_data_url) {
        setProcessedImage(data.preview_data_url)
      } else if (data.download_url) {
        // Fallback: fetch the processed image file and create an object URL
        const fileResp = await fetch(`http://localhost:8000${data.download_url}`)
        if (!fileResp.ok) throw new Error("Failed to fetch processed image")
        const blob = await fileResp.blob()
        const url = URL.createObjectURL(blob)
        setProcessedImage(url)
      } else {
        throw new Error("Invalid response: no image provided")
      }
    } catch (err) {
      setError("Failed to process image. Please try again.")
    } finally {
      setIsProcessing(false)
    }
  }

  return (
    <div className="min-h-screen gradient-bg">
      <div className="container mx-auto px-4 py-12 max-w-7xl">
        <div className="text-center mb-12">
          <div className="flex items-center justify-center gap-3 mb-4">
            <div className="p-3 rounded-full bg-primary/10 border border-primary/20">
              <Sparkles className="w-8 h-8 text-primary" />
            </div>
            <h1 className="text-5xl font-bold bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
              Image Deblurrer
            </h1>
            <div className="p-3 rounded-full bg-secondary/10 border border-secondary/20">
              <Zap className="w-8 h-8 text-secondary" />
            </div>
          </div>
          <p className="text-xl text-muted-foreground mb-2 text-balance">Richardson-Lucy Algorithm</p>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto text-pretty">
            Upload a blurry image and enhance it using advanced deconvolution techniques. Our AI-powered algorithm
            restores clarity and sharpness to your photos.
          </p>
        </div>

        <div className="grid xl:grid-cols-5 gap-8">
          <div className="xl:col-span-2 space-y-6">
            <Card className="p-8 glass-effect shadow-xl border-0">
              <div className="flex items-center gap-3 mb-6">
                <div className="w-2 h-2 rounded-full bg-primary animate-pulse"></div>
                <h2 className="text-2xl font-semibold text-card-foreground">Upload Image</h2>
              </div>
              <ImageUpload onImageSelect={handleImageSelect} />

              {imagePreview && (
                <div className="mt-6">
                  <p className="text-sm font-medium text-muted-foreground mb-3">Preview:</p>
                  <div className="relative w-full h-56 bg-gradient-to-br from-muted to-muted/50 rounded-xl overflow-hidden border border-border/50 shadow-inner">
                    <img
                      src={imagePreview || "/placeholder.svg"}
                      alt="Selected image preview"
                      className="w-full h-full object-contain"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-black/5 to-transparent pointer-events-none"></div>
                  </div>
                </div>
              )}
            </Card>

            <Card className="p-8 glass-effect shadow-xl border-0">
              <div className="flex items-center gap-3 mb-6">
                <div className="w-2 h-2 rounded-full bg-secondary animate-pulse"></div>
                <h2 className="text-2xl font-semibold text-card-foreground">Parameters</h2>
              </div>
              <ParameterControls params={params} onParamsChange={setParams} />
            </Card>

            <div className="relative">
              <Button
                onClick={handleProcess}
                disabled={!selectedImage || isProcessing}
                className="w-full h-14 text-lg font-semibold bg-gradient-to-r from-primary to-primary/80 hover:from-primary/90 hover:to-primary/70 shadow-lg hover:shadow-xl transition-all duration-300 border-0"
                size="lg"
              >
                {isProcessing ? (
                  <>
                    <Loader2 className="mr-3 h-6 w-6 animate-spin" />
                    <span className="relative">
                      Processing Image...
                      <div className="absolute inset-0 shimmer"></div>
                    </span>
                  </>
                ) : (
                  <>
                    <Sparkles className="mr-3 h-6 w-6" />
                    Process Image
                  </>
                )}
              </Button>
              {isProcessing && (
                <div className="absolute -inset-1 bg-gradient-to-r from-primary/50 to-secondary/50 rounded-lg blur opacity-30 animate-pulse"></div>
              )}
            </div>

            {error && (
              <Alert variant="destructive" className="border-destructive/20 bg-destructive/5">
                <AlertDescription className="text-destructive font-medium">{error}</AlertDescription>
              </Alert>
            )}
          </div>

          <div className="xl:col-span-3">
            <Card className="p-8 h-full glass-effect shadow-xl border-0">
              <div className="flex items-center gap-3 mb-6">
                <div className="w-2 h-2 rounded-full bg-accent animate-pulse"></div>
                <h2 className="text-2xl font-semibold text-card-foreground">Results</h2>
              </div>
              {processedImage ? (
                <ImageComparison originalImage={imagePreview!} processedImage={processedImage} />
              ) : (
                <div className="flex flex-col items-center justify-center h-96 bg-gradient-to-br from-muted/30 to-muted/10 rounded-xl border-2 border-dashed border-border/30">
                  <div className="p-6 rounded-full bg-muted/50 mb-4">
                    <Sparkles className="w-12 h-12 text-muted-foreground/50" />
                  </div>
                  <p className="text-muted-foreground text-center text-lg font-medium">
                    {selectedImage ? 'Click "Process Image" to see the magic happen' : "Upload an image to get started"}
                  </p>
                  <p className="text-muted-foreground/70 text-center text-sm mt-2">
                    Your enhanced image will appear here
                  </p>
                </div>
              )}
            </Card>
          </div>
        </div>

        <div className="mt-16 text-center">
          <div className="inline-flex items-center gap-2 px-6 py-3 bg-muted/30 rounded-full border border-border/30">
            <Zap className="w-4 h-4 text-primary" />
            <span className="text-sm text-muted-foreground">Powered by Richardson-Lucy Deconvolution Algorithm</span>
          </div>
        </div>
      </div>
    </div>
  )
}
