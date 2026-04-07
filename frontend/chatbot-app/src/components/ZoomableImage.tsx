import React from 'react';
import { View, Image, Text, StyleSheet } from 'react-native';

interface ZoomableImageProps {
  imageUrl: string;
  imageAlt?: string;
  normalStyle: any;
}

const ZoomableImage: React.FC<ZoomableImageProps> = ({ imageUrl, imageAlt, normalStyle }) => {
  return (
    <View style={styles.container}>
      <Image
        source={{ uri: imageUrl }}
        style={styles.image}
        resizeMode="contain"
      />
      
      {imageAlt && (
        <Text style={[normalStyle, styles.caption]}>
          {imageAlt}
        </Text>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    marginVertical: 8,
    width: '100%',
    alignItems: 'center',
  },
  image: {
    width: '100%',
    height: 200,
    borderRadius: 8,
  },
  caption: {
    fontSize: 12,
    fontStyle: 'italic',
    marginTop: 4,
    textAlign: 'center',
  },
});

export default ZoomableImage;
