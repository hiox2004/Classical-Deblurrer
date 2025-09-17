"use client"

import { useCallback } from "react"
import { useDropzone } from "react-dropzone"
import { Button } from "@/components/ui/button"
import { Upload, FileImage } from "lucide-react"
import { cn } from "@/lib/utils"

interface ImageUploadProps {
  onImageSelect: (file: File) => void
}

export function ImageUpload({ onImageSelect }: ImageUploadProps) {
  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0) {
        onImageSelect(acceptedFiles[0])
      }
    },
    [onImageSelect],
  )

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      "image/*": [".jpeg", ".jpg", ".png", ".gif", ".bmp", ".webp"],
    },
    multiple: false,
    maxSize: 10 * 1024 * 1024, // 10MB
  })

  return (
    <div
      {...getRootProps()}
      className={cn(
        "relative border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all duration-300",
        "hover:bg-gradient-to-br hover:from-primary/5 hover:to-secondary/5 hover:border-primary/30",
        "group overflow-hidden",
        isDragActive &&
          !isDragReject &&
          "border-primary bg-gradient-to-br from-primary/10 to-secondary/5 scale-[1.02] shadow-lg",
        isDragReject && "border-destructive bg-destructive/5 shake",
        !isDragActive && "border-border/50",
      )}
    >
      <input {...getInputProps()} />

      <div className="absolute inset-0 bg-gradient-to-r from-transparent via-primary/5 to-transparent -translate-x-full group-hover:translate-x-full transition-transform duration-1000"></div>

      <div className="relative flex flex-col items-center space-y-6">
        <div
          className={cn(
            "w-20 h-20 rounded-2xl flex items-center justify-center transition-all duration-300 shadow-inner",
            "border border-border/20",
            isDragActive && !isDragReject
              ? "bg-gradient-to-br from-primary/20 to-secondary/10 border-primary/30 scale-110"
              : "bg-gradient-to-br from-muted to-muted/50",
          )}
        >
          {isDragActive ? (
            <Upload className="w-10 h-10 text-primary animate-bounce" />
          ) : (
            <FileImage className="w-10 h-10 text-muted-foreground group-hover:text-primary transition-colors" />
          )}
        </div>

        <div className="space-y-3">
          <p className="text-xl font-semibold text-foreground">
            {isDragActive
              ? isDragReject
                ? "File type not supported"
                : "Drop your image here"
              : "Drag & Drop Your Image Here"}
          </p>
          <p className="text-sm text-muted-foreground leading-relaxed">
            Supports JPEG, PNG, GIF, BMP, WebP
            <br />
            <span className="text-xs opacity-75">Maximum file size: 10MB</span>
          </p>
        </div>

        <Button
          variant="outline"
          type="button"
          className="mt-6 bg-gradient-to-r from-background to-muted/50 border-border/50 hover:border-primary/30 hover:bg-gradient-to-r hover:from-primary/5 hover:to-secondary/5 transition-all duration-300 shadow-sm hover:shadow-md"
        >
          <Upload className="w-4 h-4 mr-2" />
          Choose File
        </Button>
      </div>
    </div>
  )
}
