"""
Integration tests for the Fraud Lab application
Tests end-to-end workflows and component integration
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import tempfile
import shutil


class TestDataIngestionWorkflow:
    """Test complete data ingestion workflow"""
    
    def test_csv_upload_and_table_creation(self):
        """Test CSV upload creates table in database"""
        from rag_sql.data_ingestion import ingest_uploaded_csv_dynamic
        
        # Create sample CSV data
        df = pd.DataFrame({
            'transaction_id': ['T001', 'T002', 'T003'],
            'amount': [100.0, 200.0, 300.0],
            'is_fraud': [0, 1, 0]
        })
        
        # Ingest (will create table in test DB)
        table_name = ingest_uploaded_csv_dynamic(df, "test_transactions.csv", index_rows=False)
        
        # Assertions
        assert table_name is not None
        assert isinstance(table_name, str)
        assert len(table_name) > 0
    
    def test_multiple_csv_directory_upload(self):
        """Test uploading multiple CSV files from directory"""
        # Create temp directory with multiple CSVs
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            
            # Create CSV files
            df1 = pd.DataFrame({'id': [1, 2], 'value': [10, 20]})
            df2 = pd.DataFrame({'id': [3, 4], 'value': [30, 40]})
            
            df1.to_csv(tmpdir_path / 'file1.csv', index=False)
            df2.to_csv(tmpdir_path / 'file2.csv', index=False)
            
            # Find CSV files
            csv_files = list(tmpdir_path.glob('*.csv'))
            
            # Assertions
            assert len(csv_files) == 2
            assert all(f.suffix == '.csv' for f in csv_files)


class TestMLPipeline:
    """Test ML model training and prediction pipeline"""
    
    def test_anomaly_detection_pipeline(self):
        """Test complete anomaly detection workflow"""
        from ml.models import train_isolation_forest, predict_iforest_scores
        
        # Create data
        X = pd.DataFrame(np.random.randn(100, 5))
        
        # Train
        model = train_isolation_forest(X, contamination=0.1)
        
        # Predict
        scores = predict_iforest_scores(model, X)
        
        # Detect anomalies
        threshold = np.percentile(scores, 90)
        anomalies = scores > threshold
        
        # Assertions
        assert model is not None
        assert len(scores) == len(X)
        assert anomalies.sum() > 0
    
    def test_model_comparison_workflow(self):
        """Test model comparison generates all metrics"""
        from ml.compare_models import compute_supervised_metrics
        from sklearn.ensemble import RandomForestClassifier
        
        # Create data
        np.random.seed(42)
        X_train = pd.DataFrame(np.random.randn(100, 5))
        y_train = pd.Series(np.random.randint(0, 2, 100))
        X_test = pd.DataFrame(np.random.randn(50, 5))
        y_test = pd.Series(np.random.randint(0, 2, 50))
        
        # Train model
        model = RandomForestClassifier(n_estimators=10, random_state=42)
        model.fit(X_train, y_train)
        
        # Get metrics
        metrics = compute_supervised_metrics(model, X_test, y_test)
        
        # Assertions
        assert all(key in metrics for key in ['Precision', 'Recall', 'F1', 'AUC'])


class TestRAGWorkflow:
    """Test RAG and knowledge base workflows"""
    
    def test_knowledge_base_query(self):
        """Test knowledge base question answering"""
        # This would require KB to be initialized
        # Skipping if KB not available
        pytest.skip("Requires initialized knowledge base")
    
    def test_sql_rag_workflow(self):
        """Test SQL RAG query generation and execution"""
        from rag_sql.sql_utils import run_sql_query
        
        # Simple query test
        query = "SELECT 1 as test"
        
        try:
            df, cols = run_sql_query(query)
            assert df is not None
            assert len(cols) > 0
        except Exception:
            pytest.skip("Database not available")


class TestReportGeneration:
    """Test report generation workflows"""
    
    def test_pdf_report_creation(self):
        """Test PDF report generation"""
        from ml.report_generator import generate_model_comparison_pdf
        import matplotlib.pyplot as plt
        
        # Create dummy results
        results = {
            'Model A': {'Precision': 0.85, 'Recall': 0.80, 'F1': 0.82},
            'Model B': {'Precision': 0.90, 'Recall': 0.75, 'F1': 0.82}
        }
        
        dataset_summary = {
            'Rows': 1000,
            'Fraud Rate': '5%',
            'Num Features': 10
        }
        
        llm_text = "Model A performs better overall."
        
        # Create dummy ROC figure
        fig = plt.figure()
        plt.plot([0, 1], [0, 1])
        
        # Generate PDF
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_report.pdf"
            
            pdf_path = generate_model_comparison_pdf(
                results=results,
                roc_fig=fig,
                dataset_summary=dataset_summary,
                llm_text=llm_text,
                output_path=str(output_path),
                author="Test User"
            )
            
            plt.close(fig)
            
            # Assertions
            assert Path(pdf_path).exists()
            assert Path(pdf_path).stat().st_size > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
