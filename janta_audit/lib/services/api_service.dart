import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/project.dart';

class ApiService {
  static const String baseUrl = 'http://localhost:8000'; // Change to your backend URL
  
  static Future<List<Project>> getProjects({
    String? state,
    String? city,
    String? pincode,
    String? department,
    String? status,
    double? minBudget,
    double? maxBudget,
    int limit = 50,
    int offset = 0,
  }) async {
    try {
      final uri = Uri.parse('$baseUrl/projects').replace(queryParameters: {
        if (state != null) 'state': state,
        if (city != null) 'city': city,
        if (pincode != null) 'pincode': pincode,
        if (department != null) 'department': department,
        if (status != null) 'status': status,
        if (minBudget != null) 'min_budget': minBudget.toString(),
        if (maxBudget != null) 'max_budget': maxBudget.toString(),
        'limit': limit.toString(),
        'offset': offset.toString(),
      });

      final response = await http.get(uri);
      
      if (response.statusCode == 200) {
        final List<dynamic> jsonData = json.decode(response.body);
        return jsonData.map((json) => Project.fromJson(json)).toList();
      } else {
        throw Exception('Failed to load projects: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error fetching projects: $e');
    }
  }

  static Future<Project> getProject(int projectId) async {
    try {
      final response = await http.get(Uri.parse('$baseUrl/projects/$projectId'));
      
      if (response.statusCode == 200) {
        final jsonData = json.decode(response.body);
        return Project.fromJson(jsonData);
      } else {
        throw Exception('Failed to load project: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error fetching project: $e');
    }
  }

  static Future<User> registerUser({
    required String mobileNumber,
    required String pincode,
    required String city,
    required String state,
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/register'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'mobile_number': mobileNumber,
          'pincode': pincode,
          'city': city,
          'state': state,
        }),
      );
      
      if (response.statusCode == 200) {
        final jsonData = json.decode(response.body);
        return User.fromJson(jsonData);
      } else {
        throw Exception('Failed to register user: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error registering user: $e');
    }
  }

  static Future<String> requestOTP(String mobileNumber) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/register'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'mobile_number': mobileNumber,
        }),
      );
      
      if (response.statusCode == 200) {
        final jsonData = json.decode(response.body);
        return jsonData['otp']; // Remove this in production
      } else {
        throw Exception('Failed to request OTP: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error requesting OTP: $e');
    }
  }

  static Future<User> verifyOTP({
    required String mobileNumber,
    required String otp,
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/verify-otp'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'mobile_number': mobileNumber,
          'otp': otp,
        }),
      );
      
      if (response.statusCode == 200) {
        final jsonData = json.decode(response.body);
        return User.fromJson(jsonData);
      } else {
        throw Exception('Failed to verify OTP: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error verifying OTP: $e');
    }
  }

  static Future<UserFeedback> submitFeedback({
    required String comment,
    String? photoUrl,
    required String rating,
    required int projectId,
    required int userId,
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/feedback'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'comment': comment,
          'photo_url': photoUrl,
          'rating': rating,
          'project_id': projectId,
          'user_id': userId,
        }),
      );
      
      if (response.statusCode == 200) {
        final jsonData = json.decode(response.body);
        return UserFeedback.fromJson(jsonData);
      } else {
        throw Exception('Failed to submit feedback: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error submitting feedback: $e');
    }
  }

  static Future<List<UserFeedback>> getProjectFeedback(int projectId) async {
    try {
      final response = await http.get(Uri.parse('$baseUrl/projects/$projectId/feedback'));
      
      if (response.statusCode == 200) {
        final List<dynamic> jsonData = json.decode(response.body);
        return jsonData.map((json) => UserFeedback.fromJson(json)).toList();
      } else {
        throw Exception('Failed to load feedback: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error fetching feedback: $e');
    }
  }

  static Future<List<AIRedFlag>> getProjectRedFlags(int projectId) async {
    try {
      final response = await http.get(Uri.parse('$baseUrl/projects/$projectId/red-flags'));
      
      if (response.statusCode == 200) {
        final List<dynamic> jsonData = json.decode(response.body);
        return jsonData.map((json) => AIRedFlag.fromJson(json)).toList();
      } else {
        throw Exception('Failed to load red flags: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error fetching red flags: $e');
    }
  }

  static Future<Project> submitProject({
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
      final response = await http.post(
        Uri.parse('$baseUrl/projects/submit'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'project_name': projectName,
          'description': description,
          'project_location': projectLocation,
          'latitude': latitude,
          'longitude': longitude,
          'budget': budget,
          'department': department,
          'start_date': startDate?.toIso8601String().split('T')[0],
          'end_date': endDate?.toIso8601String().split('T')[0],
          'source_url': sourceUrl,
          'contractor_name': contractorName,
        }),
      );
      
      if (response.statusCode == 200) {
        final jsonData = json.decode(response.body);
        return Project.fromJson(jsonData);
      } else {
        throw Exception('Failed to submit project: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error submitting project: $e');
    }
  }
}
