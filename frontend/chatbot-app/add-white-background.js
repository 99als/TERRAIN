#!/usr/bin/env node
/**
 * Add white background to PNG icons
 * Uses canvas to composite images
 */

const fs = require('fs');
const path = require('path');
const { createCanvas, loadImage } = require('canvas');

async function addWhiteBackground(inputPath, outputPath, size) {
  try {
    // Load the original image
    const image = await loadImage(inputPath);
    
    // Create canvas with specified size
    const canvas = createCanvas(size, size);
    const ctx = canvas.getContext('2d');
    
    // Fill with white background
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(0, 0, size, size);
    
    // Calculate dimensions to maintain aspect ratio
    const scale = Math.min(size / image.width, size / image.height);
    const width = image.width * scale;
    const height = image.height * scale;
    const x = (size - width) / 2;
    const y = (size - height) / 2;
    
    // Draw the image centered on white background
    ctx.drawImage(image, x, y, width, height);
    
    // Save the result
    const buffer = canvas.toBuffer('image/png');
    fs.writeFileSync(outputPath, buffer);
    
    console.log(`✓ Created ${path.basename(outputPath)} (${size}x${size})`);
  } catch (error) {
    console.error(`✗ Error processing ${outputPath}:`, error.message);
  }
}

async function main() {
  const baseDir = __dirname;
  const assetsDir = path.join(baseDir, 'assets');
  const publicDir = path.join(baseDir, 'public');
  
  const inputIcon = path.join(assetsDir, 'icon.png');
  
  if (!fs.existsSync(inputIcon)) {
    console.error('Error: icon.png not found in assets folder');
    process.exit(1);
  }
  
  console.log('Adding white backgrounds to icons...\n');
  
  const icons = [
    { size: 180, filename: 'apple-touch-icon.png' },
    { size: 192, filename: 'icon-192.png' },
    { size: 512, filename: 'icon-512.png' },
  ];
  
  for (const { size, filename } of icons) {
    // Save to both assets and public directories
    await addWhiteBackground(inputIcon, path.join(assetsDir, filename), size);
    await addWhiteBackground(inputIcon, path.join(publicDir, filename), size);
  }
  
  console.log('\n✓ All icons created with white backgrounds!');
  console.log('Run "npm run deploy:hosting" to deploy the changes.');
}

// Check if canvas module is available
try {
  require.resolve('canvas');
  main().catch(console.error);
} catch (e) {
  console.log('Installing canvas package...');
  const { execSync } = require('child_process');
  try {
    execSync('npm install --no-save canvas', { stdio: 'inherit', cwd: __dirname });
    console.log('\nPackage installed. Running script...\n');
    main().catch(console.error);
  } catch (error) {
    console.error('\nFailed to install canvas package.');
    console.error('Please install manually: npm install canvas');
    process.exit(1);
  }
}
