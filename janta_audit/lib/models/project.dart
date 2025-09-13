class Project {
  final int id;
  final String projectName;
  final String? description;
  final String? projectLocation;
  final double? latitude;
  final double? longitude;
  final String? budget;
  final String status;
  final String? department;
  final DateTime? startDate;
  final DateTime? endDate;
  final String? sourceUrl;
  final String? contractorName;
  final List<UserFeedback>? feedbacks;
  final List<AIRedFlag>? redFlags;

  Project({
    required this.id,
    required this.projectName,
    this.description,
    this.projectLocation,
    this.latitude,
    this.longitude,
    this.budget,
    required this.status,
    this.department,
    this.startDate,
    this.endDate,
    this.sourceUrl,
    this.contractorName,
    this.feedbacks,
    this.redFlags,
  });

  factory Project.fromJson(Map<String, dynamic> json) {
    return Project(
      id: json['id'],
      projectName: json['project_name'],
      description: json['description'],
      projectLocation: json['project_location'],
      latitude: json['latitude']?.toDouble(),
      longitude: json['longitude']?.toDouble(),
      budget: json['budget'],
      status: json['status'],
      department: json['department'],
      startDate: json['start_date'] != null 
          ? DateTime.parse(json['start_date']) 
          : null,
      endDate: json['end_date'] != null 
          ? DateTime.parse(json['end_date']) 
          : null,
      sourceUrl: json['source_url'],
      contractorName: json['contractor_name'],
      feedbacks: json['feedbacks'] != null
          ? (json['feedbacks'] as List)
              .map((f) => UserFeedback.fromJson(f))
              .toList()
          : null,
      redFlags: json['red_flags'] != null
          ? (json['red_flags'] as List)
              .map((r) => AIRedFlag.fromJson(r))
              .toList()
          : null,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'project_name': projectName,
      'description': description,
      'project_location': projectLocation,
      'latitude': latitude,
      'longitude': longitude,
      'budget': budget,
      'status': status,
      'department': department,
      'start_date': startDate?.toIso8601String().split('T')[0],
      'end_date': endDate?.toIso8601String().split('T')[0],
      'source_url': sourceUrl,
      'contractor_name': contractorName,
    };
  }
}

class UserFeedback {
  final int id;
  final String? comment;
  final String? photoUrl;
  final String rating;
  final DateTime timestamp;
  final int projectId;
  final int userId;
  final User? user;

  UserFeedback({
    required this.id,
    this.comment,
    this.photoUrl,
    required this.rating,
    required this.timestamp,
    required this.projectId,
    required this.userId,
    this.user,
  });

  factory UserFeedback.fromJson(Map<String, dynamic> json) {
    return UserFeedback(
      id: json['id'],
      comment: json['comment'],
      photoUrl: json['photo_url'],
      rating: json['rating'],
      timestamp: DateTime.parse(json['timestamp']),
      projectId: json['project_id'],
      userId: json['user_id'],
      user: json['user'] != null ? User.fromJson(json['user']) : null,
    );
  }
}

class AIRedFlag {
  final int id;
  final String description;
  final String flagType;
  final DateTime createdAt;
  final double confidenceScore;
  final int? projectId;
  final int? donationId;

  AIRedFlag({
    required this.id,
    required this.description,
    required this.flagType,
    required this.createdAt,
    required this.confidenceScore,
    this.projectId,
    this.donationId,
  });

  factory AIRedFlag.fromJson(Map<String, dynamic> json) {
    return AIRedFlag(
      id: json['id'],
      description: json['description'],
      flagType: json['flag_type'],
      createdAt: DateTime.parse(json['created_at']),
      confidenceScore: json['confidence_score']?.toDouble() ?? 0.0,
      projectId: json['project_id'],
      donationId: json['donation_id'],
    );
  }
}

class User {
  final int id;
  final String mobileNumber;
  final String pincode;
  final String city;
  final String state;
  final DateTime createdAt;
  final String isVerified;

  User({
    required this.id,
    required this.mobileNumber,
    required this.pincode,
    required this.city,
    required this.state,
    required this.createdAt,
    required this.isVerified,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      mobileNumber: json['mobile_number'],
      pincode: json['pincode'],
      city: json['city'],
      state: json['state'],
      createdAt: DateTime.parse(json['created_at']),
      isVerified: json['is_verified'],
    );
  }
}
