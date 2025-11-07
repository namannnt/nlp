import React, { useState, useEffect } from 'react';
import { View, StyleSheet, ScrollView, Alert } from 'react-native';
import { Text, Card, IconButton, Button, Appbar, List } from 'react-native-paper';
import * as FileSystem from 'expo-file-system';
import * as Sharing from 'expo-sharing';

export default function DownloadsScreen({ navigation }) {
  const [downloads, setDownloads] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadDownloads();
  }, []);

  const loadDownloads = async () => {
    try {
      // Mock downloads data - in a real app, you'd load from storage
      const mockDownloads = [
        {
          id: '1',
          name: 'Research Paper Analysis',
          date: '2024-11-04',
          size: '2.3 KB',
          type: 'text',
          originalLength: 1250,
          simplifiedLength: 890,
        },
        {
          id: '2',
          name: 'Legal Document Summary',
          date: '2024-11-03',
          size: '4.1 KB',
          type: 'text',
          originalLength: 2100,
          simplifiedLength: 1450,
        },
        {
          id: '3',
          name: 'Technical Manual Extract',
          date: '2024-11-02',
          size: '1.8 KB',
          type: 'text',
          originalLength: 980,
          simplifiedLength: 720,
        },
      ];
      
      setDownloads(mockDownloads);
    } catch (error) {
      console.error('Error loading downloads:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleShare = async (download) => {
    try {
      // Mock file sharing - in a real app, you'd share the actual file
      Alert.alert('Share', `Sharing: ${download.name}`);
    } catch (error) {
      Alert.alert('Error', 'Failed to share file');
    }
  };

  const handleDelete = (downloadId) => {
    Alert.alert(
      'Delete File',
      'Are you sure you want to delete this file?',
      [
        { text: 'Cancel', style: 'cancel' },
        { 
          text: 'Delete', 
          style: 'destructive',
          onPress: () => {
            setDownloads(downloads.filter(d => d.id !== downloadId));
          }
        }
      ]
    );
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric', 
      year: 'numeric' 
    });
  };

  const getReductionPercentage = (original, simplified) => {
    return Math.round(((original - simplified) / original) * 100);
  };

  return (
    <View style={styles.container}>
      <Appbar.Header style={styles.header}>
        <Appbar.BackAction onPress={() => navigation.goBack()} color="white" />
        <Appbar.Content 
          title="Downloads" 
          titleStyle={styles.headerTitle}
        />
        <Appbar.Action 
          icon="account-circle" 
          onPress={() => {}} 
          iconColor="white"
        />
      </Appbar.Header>

      <ScrollView style={styles.content} contentContainerStyle={styles.contentContainer}>
        <View style={styles.headerSection}>
          <Text variant="headlineSmall" style={styles.pageTitle}>
            Downloads
          </Text>
          <Text variant="bodyMedium" style={styles.subtitle}>
            Your processed documents and texts
          </Text>
        </View>

        {downloads.length === 0 ? (
          <Card style={styles.emptyCard}>
            <Card.Content style={styles.emptyContent}>
              <Text style={styles.emptyIcon}>📁</Text>
              <Text variant="titleMedium" style={styles.emptyTitle}>
                No Downloads Yet
              </Text>
              <Text variant="bodyMedium" style={styles.emptySubtitle}>
                Process some text to see your downloads here
              </Text>
              <Button
                mode="contained"
                onPress={() => navigation.navigate('Main')}
                style={styles.emptyButton}
                buttonColor="#7C4DFF"
              >
                Start Processing
              </Button>
            </Card.Content>
          </Card>
        ) : (
          downloads.map((download) => (
            <Card key={download.id} style={styles.downloadCard}>
              <Card.Content>
                <View style={styles.downloadHeader}>
                  <View style={styles.downloadInfo}>
                    <Text variant="titleMedium" style={styles.downloadName}>
                      {download.name}
                    </Text>
                    <Text variant="bodySmall" style={styles.downloadMeta}>
                      {formatDate(download.date)} • {download.size} • {download.type.toUpperCase()}
                    </Text>
                  </View>
                  <View style={styles.downloadActions}>
                    <IconButton
                      icon="share"
                      size={20}
                      iconColor="#7C4DFF"
                      onPress={() => handleShare(download)}
                    />
                    <IconButton
                      icon="delete"
                      size={20}
                      iconColor="#f44336"
                      onPress={() => handleDelete(download.id)}
                    />
                  </View>
                </View>
                
                <View style={styles.statsContainer}>
                  <View style={styles.statItem}>
                    <Text variant="bodySmall" style={styles.statLabel}>
                      Text Reduction
                    </Text>
                    <Text variant="titleSmall" style={styles.statValue}>
                      {getReductionPercentage(download.originalLength, download.simplifiedLength)}%
                    </Text>
                  </View>
                  <View style={styles.statDivider} />
                  <View style={styles.statItem}>
                    <Text variant="bodySmall" style={styles.statLabel}>
                      Words Saved
                    </Text>
                    <Text variant="titleSmall" style={styles.statValue}>
                      {download.originalLength - download.simplifiedLength}
                    </Text>
                  </View>
                </View>
              </Card.Content>
            </Card>
          ))
        )}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F3FF',
  },
  header: {
    backgroundColor: '#7C4DFF',
    elevation: 0,
  },
  headerTitle: {
    color: 'white',
    fontWeight: 'bold',
    fontSize: 20,
  },
  content: {
    flex: 1,
  },
  contentContainer: {
    padding: 20,
    paddingBottom: 32,
  },
  headerSection: {
    marginBottom: 24,
  },
  pageTitle: {
    color: '#333',
    fontWeight: 'bold',
    marginBottom: 4,
  },
  subtitle: {
    color: '#666',
  },
  emptyCard: {
    backgroundColor: 'white',
    borderRadius: 16,
    elevation: 2,
    shadowColor: '#7C4DFF',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
  },
  emptyContent: {
    alignItems: 'center',
    padding: 32,
  },
  emptyIcon: {
    fontSize: 48,
    marginBottom: 16,
  },
  emptyTitle: {
    color: '#333',
    fontWeight: 'bold',
    marginBottom: 8,
  },
  emptySubtitle: {
    color: '#666',
    textAlign: 'center',
    marginBottom: 24,
  },
  emptyButton: {
    borderRadius: 8,
  },
  downloadCard: {
    backgroundColor: 'white',
    borderRadius: 12,
    elevation: 2,
    marginBottom: 12,
    shadowColor: '#7C4DFF',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
  },
  downloadHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 12,
  },
  downloadInfo: {
    flex: 1,
  },
  downloadName: {
    color: '#333',
    fontWeight: '600',
    marginBottom: 4,
  },
  downloadMeta: {
    color: '#666',
  },
  downloadActions: {
    flexDirection: 'row',
  },
  statsContainer: {
    flexDirection: 'row',
    backgroundColor: '#F8F9FA',
    borderRadius: 8,
    padding: 12,
  },
  statItem: {
    flex: 1,
    alignItems: 'center',
  },
  statDivider: {
    width: 1,
    backgroundColor: '#E0E0E0',
    marginHorizontal: 12,
  },
  statLabel: {
    color: '#666',
    marginBottom: 4,
  },
  statValue: {
    color: '#7C4DFF',
    fontWeight: 'bold',
  },
});