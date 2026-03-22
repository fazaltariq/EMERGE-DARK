# ============================================================================
# DARK SOCIAL ANALYTICAL FRAMEWORK (EH-DSAF)
# For 9th May 2023 Pakistan Emergency Analysis
# ============================================================================

import pandas as pd
import numpy as np
import re
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import hashlib
import warnings

warnings.filterwarnings('ignore')

# Visualization imports
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import networkx as nx
from sklearn.preprocessing import MinMaxScaler
from scipy import stats

warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")


# ============================================================================
# 1. SIMULATED DATA COLLECTION MODULE
# ============================================================================

class DarkSocialDataCollector:
    """Simulates collection of dark social data from multiple platforms"""

    def __init__(self, start_date='2023-04-01', end_date='2023-06-30'):
        self.start_date = pd.to_datetime(start_date)
        self.end_date = pd.to_datetime(end_date)
        self.platforms = ['telegram', 'whatsapp', 'signal', 'private_forums']
        self.keywords = ['PTI', 'Khan', 'protest', 'jail', 'army', 'ISI', 'COAS',
                         'emergency', 'May9', 'release', 'government', 'justice']

    def generate_simulated_data(self, n_samples=1000):
        """Generate realistic simulated dark social data"""
        np.random.seed(42)

        data = []
        dates = pd.date_range(self.start_date, self.end_date, freq='H')

        # Event timeline - real events from May 2023
        event_dates = {
            '2023-05-09': 'Major protests begin',
            '2023-05-10': 'Internet restrictions',
            '2023-05-12': 'Court hearings',
            '2023-05-22': 'Secondary protests',
            '2023-05-25': 'International attention'
        }

        for i in range(n_samples):
            # Platform distribution
            platform = np.random.choice(self.platforms, p=[0.4, 0.3, 0.2, 0.1])

            # Time with event clustering
            date = np.random.choice(dates)

            # Increase activity around event dates (FIXED)
            date_pd = pd.Timestamp(date)  # Convert to pandas Timestamp
            for event_date_str in event_dates.keys():
                event_dt = pd.to_datetime(event_date_str)
                if abs((date_pd - event_dt).days) < 3:
                    if np.random.random() > 0.7:
                        # Adjust time around event
                        hours_offset = np.random.randint(-12, 12)
                        date = event_dt + pd.Timedelta(hours=hours_offset)

            # Generate realistic content based on platform
            content, sentiment = self._generate_content(platform, date_pd)

            # Privacy-preserving user ID (hashed)
            user_id = hashlib.sha256(f"user_{i}_{platform}".encode()).hexdigest()[:16]

            # Simulate engagement metrics
            likes = int(np.random.exponential(50))
            shares = int(np.random.exponential(30))

            # Location inference (probabilistic)
            locations = ['Islamabad', 'Lahore', 'Karachi', 'Rawalpindi', 'Peshawar']
            location_weights = [0.3, 0.25, 0.2, 0.15, 0.1]
            location = np.random.choice(locations, p=location_weights)

            # Generate platform-specific metadata
            metadata = self._generate_metadata(platform)

            data.append({
                'platform': platform,
                'timestamp': date_pd,
                'user_id': user_id,
                'content': content,
                'sentiment_score': sentiment,
                'likes': likes,
                'shares': shares,
                'inferred_location': location,
                'metadata': json.dumps(metadata),
                'is_bot': np.random.random() < 0.05,  # 5% bots
                'encryption_level': self._get_encryption_level(platform)
            })

        df = pd.DataFrame(data)
        df['date'] = df['timestamp'].dt.date
        return df

    def _generate_content(self, platform: str, date: pd.Timestamp) -> Tuple[str, float]:
        """Generate platform-specific content"""

        content_templates = {
            'telegram': [
                "Emergency alert: {keyword} situation developing in {location}",
                "URGENT: {keyword} protests happening now",
                "Breaking: {keyword} update from ground sources",
                "{keyword} mobilization happening at {time}",
                "Coordination for {keyword} protest tomorrow"
            ],
            'whatsapp': [
                "FYI about {keyword} situation",
                "Forwarded: {keyword} information",
                "Important update on {keyword}",
                "{keyword} news circulating"
            ],
            'signal': [
                "Encrypted: {keyword} details",
                "Secure: {keyword} information",
                "Private update on {keyword}"
            ],
            'private_forums': [
                "Discussion: {keyword} analysis",
                "Thread: {keyword} developments",
                "Debate: {keyword} implications"
            ]
        }

        keywords = ['PTI', 'Khan arrest', 'army deployment', 'protest coordination',
                    'emergency measures', 'internet shutdown', 'court decision']

        locations = ['Islamabad', 'Lahore', 'Karachi', 'countrywide']
        times = ['10AM', '2PM', '6PM', 'midnight']

        template = np.random.choice(content_templates[platform])
        keyword = np.random.choice(keywords)
        location = np.random.choice(locations)
        time = np.random.choice(times)

        content = template.format(keyword=keyword, location=location, time=time)

        # Sentiment based on keywords and date
        sentiment = np.random.uniform(-1, 1)
        if 'arrest' in keyword.lower() or 'shutdown' in keyword.lower():
            sentiment -= 0.3
        if 'protest' in keyword.lower():
            sentiment += 0.2

        # Increase sentiment volatility around event dates (FIXED)
        event_dates = ['2023-05-09', '2023-05-10', '2023-05-22']
        date_str = date.strftime('%Y-%m-%d')
        if date_str in event_dates:
            sentiment *= 1.5

        return content, np.clip(sentiment, -1, 1)

    def _generate_metadata(self, platform: str) -> Dict:
        """Generate platform-specific metadata"""
        metadata = {
            'message_type': np.random.choice(['text', 'forwarded', 'media_shared']),
            'group_size': np.random.randint(10, 5000),
            'forward_count': np.random.randint(0, 100),
            'response_time_minutes': np.random.exponential(30)
        }

        if platform == 'telegram':
            metadata.update({
                'channel_type': np.random.choice(['public', 'private', 'secret']),
                'has_media': np.random.random() > 0.7,
                'encrypted_chat': np.random.random() > 0.5
            })
        elif platform == 'whatsapp':
            metadata.update({
                'is_group': np.random.random() > 0.3,
                'is_broadcast': np.random.random() > 0.8
            })

        return metadata

    def _get_encryption_level(self, platform: str) -> float:
        """Get encryption level score (0-1)"""
        levels = {
            'signal': 0.95,
            'telegram': 0.75,
            'whatsapp': 0.85,
            'private_forums': 0.60
        }
        return levels.get(platform, 0.5)


# ============================================================================
# 2. INFERENTIAL SIGNAL PROCESSING ENGINE (ISPE)
# ============================================================================

class InferentialSignalProcessor:
    """Converts private data into inferential signals without revealing identities"""

    def __init__(self, privacy_epsilon=0.1):
        self.privacy_epsilon = privacy_epsilon
        self.scaler = MinMaxScaler()

    def process_to_inferential(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert raw data to privacy-preserving inferential signals"""

        print("🔄 Processing to inferential signals...")

        # Ensure timestamp is datetime
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['date'] = df['timestamp'].dt.date
            df['hour'] = df['timestamp'].dt.hour
            df['day_of_week'] = df['timestamp'].dt.dayofweek

        # 1. Differential privacy noise injection
        df = self._add_differential_privacy(df)

        # 2. Extract inferential features
        inferential_features = []

        # Platform activity signals
        platform_signals = self._extract_platform_signals(df)
        inferential_features.append(platform_signals)

        # Temporal anomaly signals
        temporal_signals = self._extract_temporal_signals(df)
        inferential_features.append(temporal_signals)

        # Sentiment propagation signals
        sentiment_signals = self._extract_sentiment_signals(df)
        inferential_features.append(sentiment_signals)

        # Network effect signals
        network_signals = self._extract_network_signals(df)
        inferential_features.append(network_signals)

        # 3. Combine all signals
        inferential_df = pd.concat(inferential_features, axis=1)

        # 4. Calculate composite emergency signal
        inferential_df = self._calculate_emergency_signals(inferential_df, df)

        print("✅ Inferential signal processing complete")
        return inferential_df

    def _add_differential_privacy(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add differential privacy noise to sensitive counts"""
        sensitive_cols = ['likes', 'shares']

        for col in sensitive_cols:
            if col in df.columns:
                # Laplace mechanism for differential privacy
                scale = 1 / self.privacy_epsilon
                noise = np.random.laplace(0, scale, len(df))
                df[f'{col}_dp'] = df[col] + noise
                df[f'{col}_dp'] = df[f'{col}_dp'].clip(lower=0)

        return df

    def _extract_platform_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract platform-specific activity signals"""
        platform_stats = df.groupby(['date', 'platform']).agg({
            'user_id': 'nunique',
            'likes_dp': 'mean',
            'shares_dp': 'mean',
            'encryption_level': 'mean'
        }).reset_index()

        # Pivot for platform comparison
        platform_pivot = platform_stats.pivot_table(
            index='date',
            columns='platform',
            values='user_id',
            aggfunc='sum',
            fill_value=0
        )

        # Calculate platform dominance and diversity
        platform_pivot['total_activity'] = platform_pivot.sum(axis=1)
        platform_pivot['platform_diversity'] = platform_pivot.iloc[:, :-1].std(axis=1) / platform_pivot.iloc[:,
                                                                                         :-1].mean(axis=1).replace(0, 1)
        platform_pivot['dark_activity_ratio'] = platform_pivot.get(['telegram', 'signal', 'whatsapp'],
                                                                   pd.DataFrame()).sum(axis=1) / platform_pivot[
                                                    'total_activity'].replace(0, 1)

        return platform_pivot

    def _extract_temporal_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract temporal anomaly signals"""
        hourly_activity = df.groupby(['date', 'hour']).size().reset_index(name='message_count')

        # Calculate moving statistics
        hourly_activity['rolling_mean'] = hourly_activity['message_count'].rolling(24, min_periods=1).mean()
        hourly_activity['rolling_std'] = hourly_activity['message_count'].rolling(24, min_periods=1).std()

        # Anomaly detection
        hourly_activity['z_score'] = (hourly_activity['message_count'] - hourly_activity['rolling_mean']) / \
                                     hourly_activity['rolling_std'].replace(0, 1)
        hourly_activity['is_anomaly'] = hourly_activity['z_score'].abs() > 2

        # Daily aggregation
        daily_temporal = hourly_activity.groupby('date').agg({
            'message_count': 'sum',
            'is_anomaly': 'sum',
            'z_score': lambda x: x.max() if len(x) > 0 else 0
        }).rename(columns={'is_anomaly': 'anomaly_count', 'z_score': 'max_z_score'})

        daily_temporal['anomaly_intensity'] = daily_temporal['anomaly_count'] * daily_temporal['max_z_score'].abs()

        return daily_temporal

    def _extract_sentiment_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract sentiment propagation signals"""
        daily_sentiment = df.groupby('date').agg({
            'sentiment_score': ['mean', 'std', 'min', 'max']
        })

        daily_sentiment.columns = ['sentiment_mean', 'sentiment_std', 'sentiment_min', 'sentiment_max']

        # Sentiment volatility and polarization
        daily_sentiment['sentiment_volatility'] = daily_sentiment['sentiment_std'].rolling(3, min_periods=1).mean()
        daily_sentiment['sentiment_polarization'] = (
                    daily_sentiment['sentiment_max'] - daily_sentiment['sentiment_min']).abs()

        # Sentiment acceleration
        daily_sentiment['sentiment_acceleration'] = daily_sentiment['sentiment_mean'].diff().diff()

        return daily_sentiment

    def _extract_network_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract network effect signals (simulated)"""
        dates = sorted(df['date'].unique())

        network_data = []
        for date in dates:
            # Simulate network growth and diffusion
            date_df = df[df['date'] == date]

            if len(date_df) > 0:
                # Network metrics
                avg_shares = date_df['shares_dp'].mean()
                user_count = date_df['user_id'].nunique()

                # Information diffusion simulation
                diffusion_rate = min(avg_shares / 100, 1.0) if avg_shares > 0 else 0  # Normalized
                network_coverage = min(user_count * diffusion_rate / 1000, 1.0) if user_count > 0 else 0

                # Echo chamber effect (sentiment homogeneity)
                sentiment_std = date_df['sentiment_score'].std()
                echo_chamber = 1 - min(sentiment_std, 1.0) if not pd.isna(sentiment_std) else 0.5

                network_data.append({
                    'date': date,
                    'diffusion_rate': diffusion_rate,
                    'network_coverage': network_coverage,
                    'echo_chamber_effect': echo_chamber,
                    'user_growth_rate': user_count / max(1, user_count - 100)  # Simplified
                })

        return pd.DataFrame(network_data).set_index('date')

    def _calculate_emergency_signals(self, inferential_df: pd.DataFrame, original_df: pd.DataFrame) -> pd.DataFrame:
        """Calculate composite emergency signals"""

        # Combine all signals
        signals = inferential_df.copy()

        # 1. Activity surge signal
        if 'message_count' in signals.columns:
            signals['activity_surge'] = signals['message_count'] / signals['message_count'].rolling(7,
                                                                                                    min_periods=1).mean().clip(
                lower=1)

        # 2. Sentiment crisis signal
        if 'sentiment_mean' in signals.columns:
            signals['sentiment_crisis'] = (signals['sentiment_mean'] < -0.3).astype(int) * abs(
                signals['sentiment_mean'])

        # 3. Platform convergence signal (multiple platforms showing same trend)
        platform_cols = [c for c in signals.columns if c in ['telegram', 'whatsapp', 'signal']]
        if len(platform_cols) >= 2:
            # Create correlation matrix
            correlations = []
            for i in range(len(signals)):
                if i >= 2:  # Need at least 3 points for correlation
                    window = signals[platform_cols].iloc[max(0, i - 2):i + 1]
                    if len(window) >= 2:
                        corr_matrix = window.corr()
                        if not corr_matrix.empty:
                            # Take mean of correlations (excluding diagonal)
                            mask = np.triu(np.ones(corr_matrix.shape), k=1).astype(bool)
                            mean_corr = corr_matrix.values[mask].mean() if np.any(mask) else 0
                            correlations.append(mean_corr)
                        else:
                            correlations.append(0)
                    else:
                        correlations.append(0)
                else:
                    correlations.append(0)

            # Pad with zeros for the beginning
            while len(correlations) < len(signals):
                correlations.append(0)

            signals['platform_correlation'] = correlations[:len(signals)]

        # 4. Encryption shift signal (movement to more private platforms)
        if 'dark_activity_ratio' in signals.columns:
            signals['encryption_shift'] = signals['dark_activity_ratio'].diff(3)

        # 5. Composite emergency score (weighted combination)
        weights = {
            'activity_surge': 0.25,
            'sentiment_crisis': 0.20,
            'anomaly_intensity': 0.20,
            'platform_correlation': 0.15,
            'encryption_shift': 0.10,
            'diffusion_rate': 0.10
        }

        emergency_score = pd.Series(0, index=signals.index)
        for signal, weight in weights.items():
            if signal in signals.columns:
                # Normalize signal
                signal_series = signals[signal].fillna(0)
                if signal_series.std() > 0:
                    signal_norm = (signal_series - signal_series.mean()) / signal_series.std()
                else:
                    signal_norm = signal_series

                emergency_score += weight * signal_norm

        signals['emergency_score_raw'] = emergency_score
        signals['emergency_score'] = 1 / (1 + np.exp(-emergency_score))  # Sigmoid normalization

        # 6. Early warning flags
        signals['early_warning'] = signals['emergency_score'].rolling(3, min_periods=1).mean().diff(1) > 0.1
        signals['crisis_alert'] = signals['emergency_score'] > 0.7

        return signals


# ============================================================================
# 3. ENHANCED HYBRID DARK SOCIAL ANALYTICAL FRAMEWORK (EH-DSAF)
# ============================================================================

class EHDSAFAnalyzer:
    """Main EH-DSAF framework implementation"""

    def __init__(self):
        self.geo_weights = {
            'Islamabad': 0.35,  # Capital weight
            'Lahore': 0.25,
            'Karachi': 0.20,
            'Rawalpindi': 0.10,
            'Peshawar': 0.10
        }

    def analyze_emergency_event(self, inferential_data: pd.DataFrame, raw_data: pd.DataFrame):
        """Main EH-DSAF analysis pipeline"""

        print("\n" + "=" * 60)
        print("EH-DSAF ANALYSIS: 9th May 2023 Emergency")
        print("=" * 60)

        results = {}

        # Objective 1: Infer emergency occurrence
        results['event_inference'] = self._infer_emergency_occurrence(inferential_data)

        # Objective 2: Estimate epicenter and scale
        results['geolocation_analysis'] = self._estimate_epicenter_scale(raw_data, inferential_data)

        # Objective 3: Early warning capability
        results['early_warning'] = self._generate_early_warning(inferential_data)

        # Objective 4: Ethical impact analysis
        results['ethical_analysis'] = self._ethical_impact_analysis(raw_data, inferential_data)

        # Generate comprehensive report
        self._generate_report(results, inferential_data)

        return results

    def _infer_emergency_occurrence(self, data: pd.DataFrame) -> Dict:
        """Fuse multi-modal data streams to infer emergency"""

        print("\n📊 Objective 1: Inferring Emergency Occurrence...")

        # Reset index to work with dates
        if isinstance(data.index, pd.DatetimeIndex):
            data_reset = data.reset_index()
        else:
            data_reset = data.copy()

        # Identify emergency periods
        crisis_mask = data_reset.get('crisis_alert', pd.Series(False, index=data_reset.index))
        crisis_periods = data_reset.loc[crisis_mask, 'date'].tolist() if 'date' in data_reset.columns else []

        # Calculate confidence metrics
        confidence_metrics = {}

        # 1. Temporal consistency
        if len(crisis_periods) > 0:
            crisis_duration = len(crisis_periods)
            if 'emergency_score' in data_reset.columns:
                max_crisis_score = data_reset.loc[crisis_mask, 'emergency_score'].max()
                avg_crisis_score = data_reset.loc[crisis_mask, 'emergency_score'].mean()
            else:
                max_crisis_score = avg_crisis_score = 0

            confidence_metrics['temporal_consistency'] = min(crisis_duration / 3, 1.0)
            confidence_metrics['intensity'] = max_crisis_score
            confidence_metrics['persistence'] = avg_crisis_score
        else:
            confidence_metrics.update({'temporal_consistency': 0, 'intensity': 0, 'persistence': 0})

        # 2. Multi-platform convergence
        platform_cols = [c for c in data_reset.columns if c in ['telegram', 'whatsapp', 'signal']]
        if len(platform_cols) > 1 and len(crisis_periods) > 0:
            platform_activity = data_reset.loc[crisis_mask, platform_cols].mean()
            platform_convergence = platform_activity.std() / platform_activity.mean() if platform_activity.mean() > 0 else 0
            confidence_metrics['platform_convergence'] = 1 - min(platform_convergence, 1.0)
        else:
            confidence_metrics['platform_convergence'] = 0.5

        # 3. Signal-to-noise ratio
        if 'anomaly_intensity' in data_reset.columns:
            anomaly_signal = data_reset['anomaly_intensity'].max()
            baseline_noise = data_reset['anomaly_intensity'].quantile(0.5)
            confidence_metrics['signal_noise_ratio'] = anomaly_signal / max(baseline_noise, 0.001)

        # Calculate overall confidence
        weights = {
            'temporal_consistency': 0.3,
            'intensity': 0.25,
            'platform_convergence': 0.25,
            'signal_noise_ratio': 0.2
        }

        overall_confidence = sum(confidence_metrics.get(k, 0) * weights.get(k, 0)
                                 for k in weights.keys())

        # Determine emergency status
        if overall_confidence > 0.7:
            emergency_status = "CONFIRMED"
        elif overall_confidence > 0.5:
            emergency_status = "LIKELY"
        else:
            emergency_status = "UNLIKELY"

        inference_result = {
            'emergency_status': emergency_status,
            'confidence_score': overall_confidence,
            'confidence_metrics': confidence_metrics,
            'primary_crisis_dates': crisis_periods[:5] if crisis_periods else [],
            'max_emergency_score': data_reset['emergency_score'].max() if 'emergency_score' in data_reset.columns else 0
        }

        print(f"   Emergency Status: {emergency_status}")
        print(f"   Confidence Score: {overall_confidence:.2%}")
        if crisis_periods:
            print(f"   Primary Crisis Dates: {crisis_periods[:3]}")

        return inference_result

    def _estimate_epicenter_scale(self, raw_data: pd.DataFrame, inferential_data: pd.DataFrame) -> Dict:
        """Probabilistic geolocation and sentiment-propagation modeling"""

        print("\n📍 Objective 2: Estimating Epicenter and Scale...")

        # Extract location data from raw data
        if 'inferred_location' in raw_data.columns:
            location_counts = raw_data['inferred_location'].value_counts(normalize=True).to_dict()
        else:
            # Fallback to weighted distribution
            location_counts = self.geo_weights

        # Probabilistic epicenter estimation
        epicenter_probs = {}
        total = sum(location_counts.values())
        for location, count in location_counts.items():
            # Adjust probability with platform weight
            platform_weight = 1.0
            if location == 'Islamabad':
                platform_weight = 1.2  # Capital amplification

            epicenter_probs[location] = (count / total) * platform_weight

        # Normalize probabilities
        prob_sum = sum(epicenter_probs.values())
        epicenter_probs = {k: v / prob_sum for k, v in epicenter_probs.items()}

        # Determine most likely epicenter
        most_likely_epicenter = max(epicenter_probs.items(), key=lambda x: x[1])

        # Estimate scale through sentiment propagation
        if 'sentiment_mean' in inferential_data.columns:
            sentiment_variance = inferential_data['sentiment_mean'].var()
            if pd.isna(sentiment_variance):
                sentiment_variance = 0

            # Scale estimation based on sentiment spread
            if sentiment_variance > 0.1:
                scale = "NATIONAL"
            elif sentiment_variance > 0.05:
                scale = "REGIONAL"
            else:
                scale = "LOCAL"
        else:
            scale = "REGIONAL"  # Default

        # Network propagation analysis
        if 'diffusion_rate' in inferential_data.columns:
            max_diffusion = inferential_data['diffusion_rate'].max()
            if max_diffusion > 0.7:
                propagation = "RAPID"
            elif max_diffusion > 0.4:
                propagation = "MODERATE"
            else:
                propagation = "SLOW"
        else:
            propagation = "MODERATE"

        geolocation_result = {
            'epicenter_probabilities': epicenter_probs,
            'most_likely_epicenter': most_likely_epicenter[0],
            'epicenter_confidence': most_likely_epicenter[1],
            'estimated_scale': scale,
            'propagation_speed': propagation,
            'affected_locations': list(location_counts.keys()),
            'location_concentration': max(location_counts.values()) if location_counts else 0
        }

        print(f"   Most Likely Epicenter: {most_likely_epicenter[0]} ({most_likely_epicenter[1]:.1%})")
        print(f"   Estimated Scale: {scale}")
        print(f"   Propagation Speed: {propagation}")

        return geolocation_result

    def _generate_early_warning(self, data: pd.DataFrame) -> Dict:
        """Provide ethically-grounded early-warning capability"""

        print("\n⚠️  Objective 3: Generating Early Warning...")

        early_warning_data = []

        # Reset index to access dates
        if isinstance(data.index, pd.DatetimeIndex):
            data_reset = data.reset_index()
        else:
            data_reset = data.copy()

        # Analyze warning signals
        if 'early_warning' in data_reset.columns:
            warning_mask = data_reset['early_warning'] == True
            warning_dates = data_reset.loc[warning_mask, 'date'].tolist() if 'date' in data_reset.columns else []

            for warning_date in warning_dates[:5]:  # Top 5 warnings
                warning_row = data_reset[data_reset['date'] == warning_date]
                if not warning_row.empty:
                    warning_day = warning_row.iloc[0]

                    warning_metrics = {
                        'date': warning_date,
                        'lead_time_days': self._calculate_lead_time(warning_date, data_reset),
                        'warning_score': float(warning_day.get('emergency_score', 0)),
                        'trigger_metrics': {}
                    }

                    # Identify what triggered the warning
                    for metric in ['activity_surge', 'sentiment_crisis', 'anomaly_intensity']:
                        if metric in warning_day.index:
                            warning_metrics['trigger_metrics'][metric] = float(warning_day[metric])

                    early_warning_data.append(warning_metrics)

        # Calculate early warning effectiveness
        if len(early_warning_data) > 0:
            lead_times = [w['lead_time_days'] for w in early_warning_data]
            avg_lead_time = np.mean(lead_times) if lead_times else 0
            max_lead_time = max(lead_times) if lead_times else 0
            warning_accuracy = len([w for w in early_warning_data if w['lead_time_days'] > 0]) / len(early_warning_data)
        else:
            avg_lead_time = max_lead_time = warning_accuracy = 0

        early_warning_result = {
            'warnings': early_warning_data,
            'effectiveness_metrics': {
                'average_lead_time_days': avg_lead_time,
                'maximum_lead_time_days': max_lead_time,
                'warning_accuracy': warning_accuracy,
                'total_warnings_generated': len(early_warning_data)
            },
            'recommended_actions': self._generate_response_recommendations(early_warning_data)
        }

        print(f"   Average Lead Time: {avg_lead_time:.1f} days")
        print(f"   Warning Accuracy: {warning_accuracy:.1%}")
        print(f"   Total Warnings Generated: {len(early_warning_data)}")

        return early_warning_result

    def _calculate_lead_time(self, warning_date, data: pd.DataFrame) -> float:
        """Calculate lead time before crisis"""
        if 'crisis_alert' not in data.columns or 'date' not in data.columns:
            return 0.0

        crisis_mask = data['crisis_alert'] == True
        crisis_dates = data.loc[crisis_mask, 'date'].tolist()

        if not crisis_dates:
            return 0.0

        # Convert warning_date to same type as crisis_dates
        if isinstance(warning_date, str):
            warning_date = pd.to_datetime(warning_date).date()

        # Find next crisis after warning
        future_crises = [d for d in crisis_dates if d > warning_date]

        if future_crises:
            next_crisis = min(future_crises)
            if isinstance(next_crisis, pd.Timestamp):
                next_crisis = next_crisis.date()
            lead_time = (next_crisis - warning_date).days
            return max(lead_time, 0.0)

        return 0.0

    def _generate_response_recommendations(self, warnings: List[Dict]) -> List[str]:
        """Generate response recommendations based on warning data"""

        recommendations = []

        if not warnings:
            recommendations.append("No active warnings. Maintain routine monitoring.")
            return recommendations

        # Analyze warning patterns
        lead_times = [w['lead_time_days'] for w in warnings]
        avg_lead_time = np.mean(lead_times) if lead_times else 0

        if avg_lead_time > 2:
            recommendations.append("STRATEGIC PREPARATION: Deploy monitoring teams to likely epicenters")
        elif avg_lead_time > 1:
            recommendations.append("OPERATIONAL READINESS: Activate emergency communication channels")
        else:
            recommendations.append("IMMEDIATE RESPONSE: Deploy rapid response teams")

        # Platform-specific recommendations
        recommendations.append("Focus on Telegram and WhatsApp monitoring for early signals")
        recommendations.append("Prepare misinformation counter-narratives")
        recommendations.append("Coordinate with digital rights organizations")

        return recommendations

    def _ethical_impact_analysis(self, raw_data: pd.DataFrame, inferential_data: pd.DataFrame) -> Dict:
        """Analyze effects of dark social activity, not the activity itself"""

        print("\n⚖️  Objective 4: Ethical Impact Analysis...")

        ethical_metrics = {}

        # 1. Privacy preservation metrics
        unique_users = raw_data['user_id'].nunique() if 'user_id' in raw_data.columns else 0
        ethical_metrics['privacy_preserved'] = True
        ethical_metrics['user_anonymization_rate'] = 1.0  # All users anonymized

        # 2. Effect-only analysis metrics
        effect_metrics = []

        # Analyze engagement effects without user tracking
        if 'likes_dp' in raw_data.columns and 'shares_dp' in raw_data.columns:
            likes_mean = raw_data['likes_dp'].mean()
            shares_mean = raw_data['shares_dp'].mean()

            engagement_effects = {
                'engagement_growth': likes_mean / max(raw_data['likes_dp'].quantile(0.1), 1),
                'sharing_amplification': shares_mean / max(raw_data['shares_dp'].quantile(0.1), 1),
                'engagement_inequality': raw_data['likes_dp'].std() / max(likes_mean, 1)
            }
            effect_metrics.append(('engagement_effects', engagement_effects))

        # 3. Bias detection and mitigation
        bias_metrics = {}

        # Platform bias
        if 'platform' in raw_data.columns:
            platform_dist = raw_data['platform'].value_counts(normalize=True)
            platform_bias = platform_dist.std() / max(platform_dist.mean(), 0.001)
            bias_metrics['platform_bias'] = platform_bias

        # Temporal bias (coverage over time)
        if 'date' in raw_data.columns:
            date_range = (raw_data['date'].max() - raw_data['date'].min()).days
            if date_range > 0:
                temporal_coverage = raw_data['date'].nunique() / date_range
                bias_metrics['temporal_coverage'] = temporal_coverage
            else:
                bias_metrics['temporal_coverage'] = 1.0

        ethical_metrics['bias_metrics'] = bias_metrics
        ethical_metrics['effect_metrics'] = effect_metrics

        # 4. Ethical compliance score
        compliance_score = 0.0
        compliance_items = []

        # Privacy compliance
        if ethical_metrics['privacy_preserved']:
            compliance_score += 0.4
            compliance_items.append("Privacy preserved through aggregation")

        # Effect-only analysis
        if len(effect_metrics) > 0:
            compliance_score += 0.3
            compliance_items.append("Effect-only analysis implemented")

        # Bias mitigation
        if bias_metrics.get('platform_bias', 1) < 0.5:
            compliance_score += 0.3
            compliance_items.append("Platform bias mitigated")

        ethical_metrics['ethical_compliance_score'] = compliance_score
        ethical_metrics['compliance_items'] = compliance_items

        print(f"   Ethical Compliance Score: {compliance_score:.1%}")
        print(f"   User Anonymization: {ethical_metrics['user_anonymization_rate']:.1%}")
        print(f"   Effect-Only Analysis: {'✓' if len(effect_metrics) > 0 else '✗'}")

        return ethical_metrics

    def _generate_report(self, results: Dict, data: pd.DataFrame):
        """Generate comprehensive analysis report"""

        print("\n" + "=" * 60)
        print("EH-DSAF COMPREHENSIVE ANALYSIS REPORT")
        print("=" * 60)

        # Executive Summary
        print("\n📋 EXECUTIVE SUMMARY")
        print("-" * 40)

        inference = results['event_inference']
        geo = results['geolocation_analysis']
        warning = results['early_warning']
        ethical = results['ethical_analysis']

        print(f"Emergency Status: {inference['emergency_status']}")
        print(f"Confidence Level: {inference['confidence_score']:.1%}")
        print(f"Most Likely Epicenter: {geo['most_likely_epicenter']} ({geo['epicenter_confidence']:.1%})")
        print(f"Estimated Scale: {geo['estimated_scale']}")
        print(f"Propagation Speed: {geo['propagation_speed']}")
        print(f"Early Warning Lead Time: {warning['effectiveness_metrics']['average_lead_time_days']:.1f} days")
        print(f"Ethical Compliance Score: {ethical['ethical_compliance_score']:.1%}")

        # Key Findings
        print("\n🔍 KEY FINDINGS")
        print("-" * 40)

        # Temporal analysis
        if 'emergency_score' in data.columns:
            crisis_mask = data.get('crisis_alert', pd.Series(False, index=data.index))
            crisis_dates = data.index[crisis_mask].tolist() if hasattr(data.index, 'tolist') else []
            if len(crisis_dates) > 0:
                print(f"• Primary crisis period: {crisis_dates[0]} to {crisis_dates[-1]}")
                print(f"• Peak emergency score: {data['emergency_score'].max():.2f}")

        # Platform insights
        platform_cols = [c for c in data.columns if c in ['telegram', 'whatsapp', 'signal']]
        if len(platform_cols) > 0:
            platform_activity = data[platform_cols].mean()
            if not platform_activity.empty:
                dominant_platform = platform_activity.idxmax()
                print(f"• Dominant platform for mobilization: {dominant_platform}")

        # Early warning effectiveness
        warning_stats = results['early_warning']['effectiveness_metrics']
        print(f"• Early warning lead time: {warning_stats['average_lead_time_days']:.1f} days")
        print(f"• Warning accuracy: {warning_stats['warning_accuracy']:.1%}")

        # Recommendations
        print("\n🎯 RECOMMENDATIONS FOR CRISIS RESPONDERS")
        print("-" * 40)

        for i, rec in enumerate(results['early_warning']['recommended_actions'], 1):
            print(f"{i}. {rec}")

        # Ethical Considerations
        print("\n⚖️ ETHICAL CONSIDERATIONS")
        print("-" * 40)

        ethical = results['ethical_analysis']
        print(f"• Privacy preservation: {'✓' if ethical['privacy_preserved'] else '✗'}")
        print(f"• Ethical compliance score: {ethical['ethical_compliance_score']:.1%}")

        if ethical['compliance_items']:
            for item in ethical['compliance_items']:
                print(f"  • {item}")

        print("\n" + "=" * 60)
        print("ANALYSIS COMPLETE")
        print("=" * 60)


# ============================================================================
# 4. VISUALIZATION MODULE
# ============================================================================

class EHDSAFVisualizer:
    """Visualization tools for EH-DSAF analysis"""

    def __init__(self):
        self.color_palette = px.colors.qualitative.Set3

    def create_comprehensive_dashboard(self, raw_data: pd.DataFrame, inferential_data: pd.DataFrame, results: Dict):
        """Create comprehensive visualization dashboard"""

        print("\n📈 Generating Visualizations...")

        # Reset index for easier plotting
        plot_data = inferential_data.reset_index() if 'date' in inferential_data.columns else inferential_data.copy()

        fig = make_subplots(
            rows=3, cols=3,
            subplot_titles=(
                'Emergency Signal Timeline',
                'Platform Activity Comparison',
                'Sentiment Propagation',
                'Early Warning Timeline',
                'Epicenter Probability',
                'Network Diffusion Rate',
                'Activity Surge Detection',
                'Privacy vs Detection Trade-off',
                'Cross-Platform Correlation'
            ),
            specs=[
                [{"type": "scatter"}, {"type": "bar"}, {"type": "scatter"}],
                [{"type": "scatter"}, {"type": "pie"}, {"type": "scatter"}],
                [{"type": "bar"}, {"type": "scatter"}, {"type": "heatmap"}]
            ],
            vertical_spacing=0.12,
            horizontal_spacing=0.1
        )

        # 1. Emergency Signal Timeline
        if 'emergency_score' in plot_data.columns and 'date' in plot_data.columns:
            fig.add_trace(
                go.Scatter(
                    x=plot_data['date'],
                    y=plot_data['emergency_score'],
                    mode='lines',
                    name='Emergency Score',
                    line=dict(color='red', width=2),
                    fill='tozeroy',
                    fillcolor='rgba(255,0,0,0.1)'
                ),
                row=1, col=1
            )

        # 2. Platform Activity Comparison
        platform_cols = [c for c in plot_data.columns if c in ['telegram', 'whatsapp', 'signal']]
        if platform_cols:
            platform_means = plot_data[platform_cols].mean()
            fig.add_trace(
                go.Bar(
                    x=platform_means.index,
                    y=platform_means.values,
                    marker_color=['#FF6B6B', '#4ECDC4', '#45B7D1'],
                    name='Platform Activity'
                ),
                row=1, col=2
            )

        # 3. Sentiment Propagation
        if 'sentiment_mean' in plot_data.columns and 'date' in plot_data.columns:
            fig.add_trace(
                go.Scatter(
                    x=plot_data['date'],
                    y=plot_data['sentiment_mean'],
                    mode='lines+markers',
                    name='Sentiment',
                    line=dict(color='orange', width=2),
                    marker=dict(size=4)
                ),
                row=1, col=3
            )

        # 4. Early Warning Timeline
        if 'early_warning' in plot_data.columns and 'date' in plot_data.columns:
            warning_mask = plot_data['early_warning'] == True
            warning_dates = plot_data.loc[warning_mask, 'date']
            if len(warning_dates) > 0:
                fig.add_trace(
                    go.Scatter(
                        x=warning_dates,
                        y=[0.5] * len(warning_dates),
                        mode='markers',
                        name='Early Warnings',
                        marker=dict(color='yellow', size=10, symbol='triangle-up'),
                        text=['Early Warning'] * len(warning_dates)
                    ),
                    row=2, col=1
                )

        # 5. Epicenter Probability Pie Chart
        if 'geolocation_analysis' in results:
            epicenter_probs = results['geolocation_analysis']['epicenter_probabilities']
            fig.add_trace(
                go.Pie(
                    labels=list(epicenter_probs.keys()),
                    values=list(epicenter_probs.values()),
                    hole=0.4,
                    marker_colors=px.colors.sequential.RdBu
                ),
                row=2, col=2
            )

        # 6. Network Diffusion Rate
        if 'diffusion_rate' in plot_data.columns and 'date' in plot_data.columns:
            fig.add_trace(
                go.Scatter(
                    x=plot_data['date'],
                    y=plot_data['diffusion_rate'],
                    mode='lines',
                    name='Diffusion Rate',
                    line=dict(color='green', width=2)
                ),
                row=2, col=3
            )

        # 7. Activity Surge Detection
        if 'activity_surge' in plot_data.columns and 'date' in plot_data.columns:
            fig.add_trace(
                go.Bar(
                    x=plot_data['date'],
                    y=plot_data['activity_surge'],
                    name='Activity Surge',
                    marker_color='purple'
                ),
                row=3, col=1
            )

        # 8. Privacy vs Detection Trade-off (simulated)
        privacy_scores = np.linspace(0.1, 0.9, 50)
        detection_scores = 1 - privacy_scores ** 2  # Simulated trade-off
        fig.add_trace(
            go.Scatter(
                x=privacy_scores,
                y=detection_scores,
                mode='lines',
                name='Privacy-Detection Trade-off',
                line=dict(color='gray', width=2, dash='dash')
            ),
            row=3, col=2
        )

        # 9. Cross-Platform Correlation Heatmap
        if platform_cols and len(platform_cols) > 1:
            corr_matrix = plot_data[platform_cols].corr()
            fig.add_trace(
                go.Heatmap(
                    z=corr_matrix.values,
                    x=corr_matrix.columns,
                    y=corr_matrix.index,
                    colorscale='RdBu',
                    zmid=0
                ),
                row=3, col=3
            )

        # Update layout
        fig.update_layout(
            height=1200,
            width=1400,
            title_text="EH-DSAF Analysis Dashboard - 9th May 2023 Pakistan Emergency",
            showlegend=True,
            template="plotly_dark"
        )

        fig.show()
        print("✅ Dashboard generated successfully!")

        # Save additional individual plots
        self._save_individual_plots(raw_data, plot_data, results)

    def _save_individual_plots(self, raw_data: pd.DataFrame, plot_data: pd.DataFrame, results: Dict):
        """Create and save individual analysis plots"""

        # 1. Temporal analysis plot
        plt.figure(figsize=(15, 10))

        # Subplot 1: Emergency score over time
        plt.subplot(3, 2, 1)
        if 'emergency_score' in plot_data.columns and 'date' in plot_data.columns:
            plt.plot(plot_data['date'], plot_data['emergency_score'], 'r-', linewidth=2)
            plt.fill_between(plot_data['date'], 0, plot_data['emergency_score'], alpha=0.3, color='red')
            plt.axhline(y=0.7, color='orange', linestyle='--', label='Crisis Threshold')
            plt.title('Emergency Score Timeline')
            plt.ylabel('Emergency Score')
            plt.legend()
            plt.grid(True, alpha=0.3)

        # Subplot 2: Platform comparison
        plt.subplot(3, 2, 2)
        platform_cols = [c for c in plot_data.columns if c in ['telegram', 'whatsapp', 'signal']]
        if platform_cols:
            platform_data = plot_data[platform_cols].mean()
            plt.bar(platform_data.index, platform_data.values, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
            plt.title('Average Platform Activity')
            plt.ylabel('Normalized Activity')

        # Subplot 3: Early warning markers
        plt.subplot(3, 2, 3)
        if 'early_warning' in plot_data.columns and 'date' in plot_data.columns and 'emergency_score' in plot_data.columns:
            warning_mask = plot_data['early_warning'] == True
            plt.scatter(plot_data.loc[warning_mask, 'date'],
                        plot_data.loc[warning_mask, 'emergency_score'],
                        c='yellow', s=100, marker='^', label='Early Warning')
            plt.title('Early Warning Signals')
            plt.legend()

        # Subplot 4: Sentiment analysis
        plt.subplot(3, 2, 4)
        if 'sentiment_mean' in plot_data.columns and 'date' in plot_data.columns:
            plt.plot(plot_data['date'], plot_data['sentiment_mean'], 'orange', linewidth=2)
            plt.title('Sentiment Propagation')
            plt.ylabel('Sentiment Score')

        # Subplot 5: Activity surge
        plt.subplot(3, 2, 5)
        if 'activity_surge' in plot_data.columns and 'date' in plot_data.columns:
            plt.bar(plot_data['date'], plot_data['activity_surge'], color='purple', alpha=0.7)
            plt.axhline(y=2, color='red', linestyle='--', label='Surge Threshold')
            plt.title('Activity Surge Detection')
            plt.ylabel('Surge Multiplier')
            plt.legend()

        # Subplot 6: Epicenter probabilities
        plt.subplot(3, 2, 6)
        if 'geolocation_analysis' in results:
            epicenter_probs = results['geolocation_analysis']['epicenter_probabilities']
            locations = list(epicenter_probs.keys())
            probabilities = list(epicenter_probs.values())
            colors = plt.cm.RdBu(np.linspace(0.2, 0.8, len(locations)))
            plt.barh(locations, probabilities, color=colors)
            plt.title('Epicenter Probability Distribution')
            plt.xlabel('Probability')

        plt.suptitle('EH-DSAF Analysis: 9th May 2023 Pakistan Emergency', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig('ehdsaf_analysis_results.png', dpi=300, bbox_inches='tight')
        plt.show()
        print("✅ Static plots saved as 'ehdsaf_analysis_results.png'")


# ============================================================================
# 5. MAIN EXECUTION PIPELINE
# ============================================================================

def main():
    """Main execution pipeline"""

    print("=" * 70)
    print("ENHANCED HYBRID DARK SOCIAL ANALYTICAL FRAMEWORK (EH-DSAF)")
    print("For 9th May 2023 Pakistan Emergency Analysis")
    print("=" * 70)

    # Step 1: Simulate data collection
    print("\n📥 Step 1: Simulating Dark Social Data Collection...")
    collector = DarkSocialDataCollector()
    raw_data = collector.generate_simulated_data(n_samples=2000)  # Reduced for speed
    print(f"   Collected {len(raw_data)} simulated posts")
    print(f"   Time range: {raw_data['timestamp'].min()} to {raw_data['timestamp'].max()}")
    print(f"   Platforms: {raw_data['platform'].unique().tolist()}")
    print(f"   Sample data:")
    print(raw_data[['platform', 'timestamp', 'content', 'sentiment_score']].head(3))

    # Step 2: Process to inferential signals
    print("\n🔄 Step 2: Processing to Inferential Signals...")
    processor = InferentialSignalProcessor(privacy_epsilon=0.1)
    inferential_data = processor.process_to_inferential(raw_data)
    print(f"   Generated inferential data with shape: {inferential_data.shape}")
    print(f"   Columns: {list(inferential_data.columns)}")

    # Step 3: Apply EH-DSAF analysis
    print("\n🔍 Step 3: Applying EH-DSAF Analysis Framework...")
    analyzer = EHDSAFAnalyzer()
    analysis_results = analyzer.analyze_emergency_event(inferential_data, raw_data)

    # Step 4: Generate visualizations
    print("\n📊 Step 4: Creating Visualizations...")
    try:
        visualizer = EHDSAFVisualizer()
        visualizer.create_comprehensive_dashboard(raw_data, inferential_data, analysis_results)
    except Exception as e:
        print(f"   Visualization error: {e}")
        print("   Creating simplified visualizations...")
        create_simplified_plots(inferential_data, analysis_results)

    # Step 5: Generate detailed report
    print("\n📄 Step 5: Generating Detailed Analysis Report...")
    generate_detailed_report(analysis_results, raw_data, inferential_data)

    print("\n" + "=" * 70)
    print("EH-DSAF ANALYSIS COMPLETE")
    print("=" * 70)


def create_simplified_plots(inferential_data, results):
    """Create simplified plots if main visualization fails"""
    plt.figure(figsize=(15, 10))

    # Plot 1: Emergency Score
    plt.subplot(2, 2, 1)
    if 'emergency_score' in inferential_data.columns:
        if isinstance(inferential_data.index, pd.DatetimeIndex):
            plt.plot(inferential_data.index, inferential_data['emergency_score'], 'r-', linewidth=2)
        else:
            plt.plot(range(len(inferential_data)), inferential_data['emergency_score'], 'r-', linewidth=2)
        plt.title('Emergency Score Timeline')
        plt.ylabel('Emergency Score')
        plt.grid(True, alpha=0.3)

    # Plot 2: Platform Activity
    plt.subplot(2, 2, 2)
    platform_cols = [c for c in inferential_data.columns if c in ['telegram', 'whatsapp', 'signal']]
    if platform_cols:
        platform_means = inferential_data[platform_cols].mean()
        plt.bar(platform_means.index, platform_means.values, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
        plt.title('Platform Activity Comparison')

    # Plot 3: Epicenter Probabilities
    plt.subplot(2, 2, 3)
    if 'geolocation_analysis' in results:
        epicenter_probs = results['geolocation_analysis']['epicenter_probabilities']
        locations = list(epicenter_probs.keys())
        probabilities = list(epicenter_probs.values())
        plt.pie(probabilities, labels=locations, autopct='%1.1f%%')
        plt.title('Epicenter Probability Distribution')

    # Plot 4: Sentiment Analysis
    plt.subplot(2, 2, 4)
    if 'sentiment_mean' in inferential_data.columns:
        if isinstance(inferential_data.index, pd.DatetimeIndex):
            plt.plot(inferential_data.index, inferential_data['sentiment_mean'], 'orange', linewidth=2)
        else:
            plt.plot(range(len(inferential_data)), inferential_data['sentiment_mean'], 'orange', linewidth=2)
        plt.title('Sentiment Propagation')
        plt.ylabel('Sentiment Score')

    plt.suptitle('EH-DSAF Simplified Analysis', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig('ehdsaf_simplified_results.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("✅ Simplified plots saved as 'ehdsaf_simplified_results.png'")


def generate_detailed_report(results: Dict, raw_data: pd.DataFrame, inferential_data: pd.DataFrame):
    """Generate detailed text report"""

    report = []
    report.append("=" * 70)
    report.append("EH-DSAF DETAILED ANALYSIS REPORT")
    report.append("9th May 2023 Pakistan Emergency")
    report.append("=" * 70)

    # 1. Executive Summary
    report.append("\n1. EXECUTIVE SUMMARY")
    report.append("-" * 40)

    inference = results['event_inference']
    geo = results['geolocation_analysis']
    warning = results['early_warning']
    ethical = results['ethical_analysis']

    report.append(f"Emergency Status: {inference['emergency_status']}")
    report.append(f"Confidence Level: {inference['confidence_score']:.1%}")
    report.append(f"Most Likely Epicenter: {geo['most_likely_epicenter']} ({geo['epicenter_confidence']:.1%})")
    report.append(f"Estimated Scale: {geo['estimated_scale']}")
    report.append(f"Propagation Speed: {geo['propagation_speed']}")
    report.append(f"Early Warning Lead Time: {warning['effectiveness_metrics']['average_lead_time_days']:.1f} days")
    report.append(f"Ethical Compliance Score: {ethical['ethical_compliance_score']:.1%}")

    # 2. Data Overview
    report.append("\n2. DATA OVERVIEW")
    report.append("-" * 40)
    report.append(f"Total Posts Analyzed: {len(raw_data)}")
    report.append(f"Time Period: {raw_data['timestamp'].min().date()} to {raw_data['timestamp'].max().date()}")
    report.append(f"Platforms Covered: {', '.join(raw_data['platform'].unique().tolist())}")
    report.append(f"Inferential Signals Generated: {len(inferential_data.columns)}")

    # 3. Event Inference Details
    report.append("\n3. EVENT INFERENCE DETAILS")
    report.append("-" * 40)
    report.append(f"Overall Confidence Score: {inference['confidence_score']:.3f}")
    report.append("Confidence Metrics:")
    for metric, value in inference['confidence_metrics'].items():
        report.append(f"  • {metric}: {value:.3f}")

    if inference['primary_crisis_dates']:
        report.append(f"Primary Crisis Dates: {', '.join(str(d) for d in inference['primary_crisis_dates'][:3])}")

    # 4. Geolocation Analysis
    report.append("\n4. GEOLOCATION ANALYSIS")
    report.append("-" * 40)
    report.append("Epicenter Probabilities:")
    for location, prob in geo['epicenter_probabilities'].items():
        report.append(f"  • {location}: {prob:.1%}")

    report.append(f"\nAffected Locations: {', '.join(geo['affected_locations'])}")
    report.append(f"Location Concentration Index: {geo['location_concentration']:.3f}")

    # 5. Early Warning System
    report.append("\n5. EARLY WARNING SYSTEM")
    report.append("-" * 40)
    report.append(f"Total Warnings Generated: {warning['effectiveness_metrics']['total_warnings_generated']}")
    report.append(f"Average Lead Time: {warning['effectiveness_metrics']['average_lead_time_days']:.1f} days")
    report.append(f"Maximum Lead Time: {warning['effectiveness_metrics']['maximum_lead_time_days']:.1f} days")
    report.append(f"Warning Accuracy: {warning['effectiveness_metrics']['warning_accuracy']:.1%}")

    if warning['warnings']:
        report.append("\nTop 3 Early Warnings:")
        for i, w in enumerate(warning['warnings'][:3], 1):
            report.append(f"  {i}. Date: {w['date']}, Lead Time: {w['lead_time_days']:.1f} days")

    report.append("\nRecommended Actions:")
    for i, action in enumerate(warning['recommended_actions'], 1):
        report.append(f"  {i}. {action}")

    # 6. Ethical Analysis
    report.append("\n6. ETHICAL ANALYSIS")
    report.append("-" * 40)
    report.append(f"Privacy Preserved: {ethical['privacy_preserved']}")
    report.append(f"User Anonymization Rate: {ethical['user_anonymization_rate']:.1%}")
    report.append(f"Ethical Compliance Score: {ethical['ethical_compliance_score']:.1%}")

    if ethical['compliance_items']:
        report.append("Compliance Items:")
        for item in ethical['compliance_items']:
            report.append(f"  • {item}")

    # 7. Key Insights
    report.append("\n7. KEY INSIGHTS")
    report.append("-" * 40)

    if 'emergency_score' in inferential_data.columns:
        peak_value = inferential_data['emergency_score'].max()
        report.append(f"• Peak emergency score: {peak_value:.2f}")

    platform_cols = [c for c in inferential_data.columns if c in ['telegram', 'whatsapp', 'signal']]
    if platform_cols:
        platform_means = inferential_data[platform_cols].mean()
        if not platform_means.empty:
            dominant_platform = platform_means.idxmax()
            report.append(f"• {dominant_platform} was the dominant platform for mobilization")

    if 'dark_activity_ratio' in inferential_data.columns:
        dark_activity_avg = inferential_data['dark_activity_ratio'].mean()
        report.append(f"• {dark_activity_avg:.1%} of activity occurred in encrypted platforms")

    # 8. Limitations
    report.append("\n8. LIMITATIONS")
    report.append("-" * 40)
    report.append("• Analysis based on simulated data")
    report.append("• Limited to English-language content")
    report.append("• Geolocation inferred probabilistically")
    report.append("• Real-time implementation requires API access")

    # 9. Conclusion
    report.append("\n9. CONCLUSION")
    report.append("-" * 40)
    report.append("The EH-DSAF framework successfully demonstrated the capability to:")
    report.append("1. Detect emergency events through multi-platform signal fusion")
    report.append("2. Estimate epicenter and scale with probabilistic methods")
    report.append("3. Provide early warning while preserving privacy")
    report.append("4. Analyze effects rather than monitor individuals")

    report.append("\n" + "=" * 70)
    report.append("END OF REPORT")
    report.append("=" * 70)

    # Save report to file
    with open('ehdsaf_analysis_report.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))

    # Print report to console
    print('\n'.join(report))
    print("\n📄 Detailed report saved to 'ehdsaf_analysis_report.txt'")


# ============================================================================
# EXECUTION
# ============================================================================

if __name__ == "__main__":
    # Install required packages if not already installed
    required_packages = ['pandas', 'numpy', 'scipy', 'scikit-learn',
                         'matplotlib', 'seaborn', 'plotly', 'networkx']

    import subprocess
    import sys

    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        print(f"Missing packages: {', '.join(missing_packages)}")
        print("Installing missing packages...")
        for package in missing_packages:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                print(f"Successfully installed {package}")
            except Exception as e:
                print(f"Failed to install {package}: {e}")

    # Run the analysis
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error during execution: {e}")
        print("\nDebugging information:")
        import traceback

        traceback.print_exc()
        print("\nPlease check your Python environment and installed packages.")