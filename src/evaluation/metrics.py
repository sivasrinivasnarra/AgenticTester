"""Evaluation metrics for test case generation quality."""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import statistics
from loguru import logger

from ..models import TestCase, GenerationResponse, UserFeedback


class EvaluationMetrics:
    """Calculate and track evaluation metrics for test case generation."""
    
    def __init__(self):
        self.metrics_history = []
    
    def calculate_coverage_metrics(self, test_cases: List[TestCase], requested_categories: List[str]) -> Dict[str, Any]:
        """Calculate coverage metrics for generated test cases."""
        if not test_cases:
            return {"coverage_percentage": 0.0, "category_coverage": {}}
        
        # Calculate category coverage
        category_coverage = {}
        for category in requested_categories:
            category_cases = [tc for tc in test_cases if tc.category.value == category]
            coverage = len(category_cases) / len(test_cases) * 100 if test_cases else 0
            category_coverage[category] = {
                "count": len(category_cases),
                "percentage": coverage
            }
        
        # Overall coverage
        total_coverage = sum(cat["percentage"] for cat in category_coverage.values()) / len(requested_categories) if requested_categories else 0
        
        return {
            "coverage_percentage": total_coverage,
            "category_coverage": category_coverage,
            "total_cases": len(test_cases),
            "requested_categories": len(requested_categories)
        }
    
    def calculate_completeness_metrics(self, test_cases: List[TestCase]) -> Dict[str, Any]:
        """Calculate completeness metrics for test cases."""
        if not test_cases:
            return {"completeness_score": 0.0, "missing_fields": []}
        
        total_cases = len(test_cases)
        completeness_scores = []
        missing_fields = []
        
        required_fields = [
            "serial_number", "category", "sub_category", 
            "test_description", "acceptance_criteria", "source_references"
        ]
        
        for case in test_cases:
            case_score = 0
            case_missing = []
            
            for field in required_fields:
                value = getattr(case, field, None)
                if value and (not isinstance(value, list) or len(value) > 0):
                    case_score += 1
                else:
                    case_missing.append(field)
            
            completeness_scores.append(case_score / len(required_fields))
            missing_fields.extend(case_missing)
        
        # Calculate overall completeness
        overall_completeness = statistics.mean(completeness_scores) * 100
        
        # Count missing fields
        field_counts = {}
        for field in missing_fields:
            field_counts[field] = field_counts.get(field, 0) + 1
        
        return {
            "completeness_score": overall_completeness,
            "missing_fields": field_counts,
            "average_case_completeness": statistics.mean(completeness_scores),
            "total_cases": total_cases
        }
    
    def calculate_quality_metrics(self, test_cases: List[TestCase]) -> Dict[str, Any]:
        """Calculate quality metrics for test cases."""
        if not test_cases:
            return {"quality_score": 0.0, "quality_indicators": {}}
        
        quality_indicators = {
            "has_measurable_criteria": 0,
            "has_specific_references": 0,
            "has_detailed_description": 0,
            "has_equipment_parameters": 0
        }
        
        for case in test_cases:
            # Check for measurable criteria (contains numbers, ranges, or specific values)
            if any(char.isdigit() for char in case.acceptance_criteria):
                quality_indicators["has_measurable_criteria"] += 1
            
            # Check for specific 3GPP references
            if any("3GPP" in ref for ref in case.source_references):
                quality_indicators["has_specific_references"] += 1
            
            # Check for detailed description (length > 50 characters)
            if len(case.test_description) > 50:
                quality_indicators["has_detailed_description"] += 1
            
            # Check for equipment parameters
            if case.equipment_parameters:
                quality_indicators["has_equipment_parameters"] += 1
        
        # Calculate percentages
        total_cases = len(test_cases)
        for key in quality_indicators:
            quality_indicators[key] = (quality_indicators[key] / total_cases) * 100
        
        # Overall quality score
        quality_score = statistics.mean(quality_indicators.values())
        
        return {
            "quality_score": quality_score,
            "quality_indicators": quality_indicators,
            "total_cases": total_cases
        }
    
    def calculate_user_satisfaction_metrics(self, feedback_list: List[UserFeedback]) -> Dict[str, Any]:
        """Calculate user satisfaction metrics from feedback."""
        if not feedback_list:
            return {"satisfaction_score": 0.0, "feedback_count": 0}
        
        ratings = [fb.rating for fb in feedback_list]
        comments = [fb.comments for fb in feedback_list if fb.comments]
        
        return {
            "satisfaction_score": statistics.mean(ratings),
            "feedback_count": len(feedback_list),
            "rating_distribution": {
                "1": ratings.count(1),
                "2": ratings.count(2),
                "3": ratings.count(3),
                "4": ratings.count(4),
                "5": ratings.count(5)
            },
            "comments_count": len(comments),
            "average_rating": statistics.mean(ratings)
        }
    
    def calculate_generation_efficiency_metrics(self, response: GenerationResponse) -> Dict[str, Any]:
        """Calculate efficiency metrics for test case generation."""
        metadata = response.generation_metadata
        
        return {
            "generation_time": metadata.get("generation_time", 0),
            "chunks_retrieved": metadata.get("gpp_chunks_retrieved", 0),
            "web_results_found": metadata.get("web_results_found", 0),
            "test_cases_per_minute": len(response.test_cases) / max(metadata.get("generation_time", 1), 1) * 60,
            "llm_provider": metadata.get("llm_provider", "unknown")
        }
    
    def calculate_comprehensive_metrics(
        self, 
        response: GenerationResponse, 
        requested_categories: List[str],
        feedback_list: List[UserFeedback] = None
    ) -> Dict[str, Any]:
        """Calculate comprehensive evaluation metrics."""
        feedback_list = feedback_list or []
        
        metrics = {
            "timestamp": datetime.utcnow().isoformat(),
            "request_id": response.request_id,
            "coverage": self.calculate_coverage_metrics(response.test_cases, requested_categories),
            "completeness": self.calculate_completeness_metrics(response.test_cases),
            "quality": self.calculate_quality_metrics(response.test_cases),
            "efficiency": self.calculate_generation_efficiency_metrics(response),
            "user_satisfaction": self.calculate_user_satisfaction_metrics(feedback_list)
        }
        
        # Calculate overall score
        scores = [
            metrics["coverage"]["coverage_percentage"],
            metrics["completeness"]["completeness_score"],
            metrics["quality"]["quality_score"],
            metrics["user_satisfaction"]["satisfaction_score"] * 20  # Convert 1-5 scale to 0-100
        ]
        
        metrics["overall_score"] = statistics.mean(scores)
        
        # Store in history
        self.metrics_history.append(metrics)
        
        return metrics
    
    def get_historical_metrics(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get metrics from the last N days."""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        return [
            metrics for metrics in self.metrics_history
            if datetime.fromisoformat(metrics["timestamp"]) >= cutoff_date
        ]
    
    def get_aggregate_metrics(self, days: int = 30) -> Dict[str, Any]:
        """Get aggregate metrics over a time period."""
        historical = self.get_historical_metrics(days)
        
        if not historical:
            return {"message": "No metrics available for the specified period"}
        
        # Aggregate scores
        overall_scores = [m["overall_score"] for m in historical]
        coverage_scores = [m["coverage"]["coverage_percentage"] for m in historical]
        completeness_scores = [m["completeness"]["completeness_score"] for m in historical]
        quality_scores = [m["quality"]["quality_score"] for m in historical]
        
        return {
            "period_days": days,
            "total_evaluations": len(historical),
            "average_overall_score": statistics.mean(overall_scores),
            "average_coverage": statistics.mean(coverage_scores),
            "average_completeness": statistics.mean(completeness_scores),
            "average_quality": statistics.mean(quality_scores),
            "score_trend": "improving" if len(overall_scores) > 1 and overall_scores[-1] > overall_scores[0] else "stable"
        }
    
    def export_metrics(self, filepath: str) -> bool:
        """Export metrics to a file."""
        try:
            import json
            
            with open(filepath, 'w') as f:
                json.dump(self.metrics_history, f, indent=2)
            
            logger.info(f"Exported {len(self.metrics_history)} metrics to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to export metrics: {e}")
            return False
