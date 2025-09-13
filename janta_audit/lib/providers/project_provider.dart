import 'package:flutter/material.dart';
import '../models/project.dart';
import '../services/api_service.dart';

class ProjectProvider with ChangeNotifier {
  List<Project> _projects = [];
  bool _isLoading = false;
  String? _error;
  
  // Filter parameters
  String? _selectedState;
  String? _selectedCity;
  String? _selectedDepartment;
  String? _selectedStatus;
  double? _minBudget;
  double? _maxBudget;

  // Getters
  List<Project> get projects => _projects;
  bool get isLoading => _isLoading;
  String? get error => _error;
  String? get selectedState => _selectedState;
  String? get selectedCity => _selectedCity;
  String? get selectedDepartment => _selectedDepartment;
  String? get selectedStatus => _selectedStatus;
  double? get minBudget => _minBudget;
  double? get maxBudget => _maxBudget;

  // Load projects with current filters
  Future<void> loadProjects() async {
    _setLoading(true);
    _clearError();

    try {
      final projects = await ApiService.getProjects(
        state: _selectedState,
        city: _selectedCity,
        department: _selectedDepartment,
        status: _selectedStatus,
        minBudget: _minBudget,
        maxBudget: _maxBudget,
      );
      
      _projects = projects;
      notifyListeners();
    } catch (e) {
      _setError('Failed to load projects: $e');
    } finally {
      _setLoading(false);
    }
  }

  // Load a specific project
  Future<Project?> loadProject(int projectId) async {
    try {
      return await ApiService.getProject(projectId);
    } catch (e) {
      _setError('Failed to load project: $e');
      return null;
    }
  }

  // Apply filters
  void applyFilters({
    String? state,
    String? city,
    String? department,
    String? status,
    double? minBudget,
    double? maxBudget,
  }) {
    _selectedState = state;
    _selectedCity = city;
    _selectedDepartment = department;
    _selectedStatus = status;
    _minBudget = minBudget;
    _maxBudget = maxBudget;
    
    notifyListeners();
    loadProjects();
  }

  // Clear all filters
  void clearFilters() {
    _selectedState = null;
    _selectedCity = null;
    _selectedDepartment = null;
    _selectedStatus = null;
    _minBudget = null;
    _maxBudget = null;
    
    notifyListeners();
    loadProjects();
  }

  // Submit feedback
  Future<bool> submitFeedback({
    required String comment,
    String? photoUrl,
    required String rating,
    required int projectId,
    required int userId,
  }) async {
    try {
      await ApiService.submitFeedback(
        comment: comment,
        photoUrl: photoUrl,
        rating: rating,
        projectId: projectId,
        userId: userId,
      );
      return true;
    } catch (e) {
      _setError('Failed to submit feedback: $e');
      return false;
    }
  }

  // Submit new project
  Future<bool> submitProject({
    required String projectName,
    String? description,
    String? projectLocation,
    double? latitude,
    double? longitude,
    String? budget,
    String? department,
    DateTime? startDate,
    DateTime? endDate,
    String? sourceUrl,
    String? contractorName,
  }) async {
    try {
      await ApiService.submitProject(
        projectName: projectName,
        description: description,
        projectLocation: projectLocation,
        latitude: latitude,
        longitude: longitude,
        budget: budget,
        department: department,
        startDate: startDate,
        endDate: endDate,
        sourceUrl: sourceUrl,
        contractorName: contractorName,
      );
      return true;
    } catch (e) {
      _setError('Failed to submit project: $e');
      return false;
    }
  }

  // Helper methods
  void _setLoading(bool loading) {
    _isLoading = loading;
    notifyListeners();
  }

  void _setError(String error) {
    _error = error;
    notifyListeners();
  }

  void _clearError() {
    _error = null;
  }

  // Get projects by status
  List<Project> getProjectsByStatus(String status) {
    return _projects.where((project) => project.status.toLowerCase() == status.toLowerCase()).toList();
  }

  // Get projects with red flags
  List<Project> getProjectsWithRedFlags() {
    return _projects.where((project) => 
        project.redFlags != null && project.redFlags!.isNotEmpty).toList();
  }

  // Get project statistics
  Map<String, int> getProjectStats() {
    final stats = <String, int>{};
    
    for (final project in _projects) {
      final status = project.status.toLowerCase();
      stats[status] = (stats[status] ?? 0) + 1;
    }
    
    return stats;
  }
}
