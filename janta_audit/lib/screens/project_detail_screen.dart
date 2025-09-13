import 'package:flutter/material.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../models/project.dart';
import '../services/api_service.dart';
import '../widgets/feedback_form.dart';
import '../widgets/red_flag_card.dart';

class ProjectDetailScreen extends StatefulWidget {
  final Project project;

  const ProjectDetailScreen({
    super.key,
    required this.project,
  });

  @override
  State<ProjectDetailScreen> createState() => _ProjectDetailScreenState();
}

class _ProjectDetailScreenState extends State<ProjectDetailScreen>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  List<UserFeedback> _feedbacks = [];
  List<AIRedFlag> _redFlags = [];
  bool _isLoadingFeedbacks = true;
  bool _isLoadingRedFlags = true;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
    _loadFeedbacks();
    _loadRedFlags();
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  Future<void> _loadFeedbacks() async {
    try {
      final feedbacks = await ApiService.getProjectFeedback(widget.project.id);
      setState(() {
        _feedbacks = feedbacks;
        _isLoadingFeedbacks = false;
      });
    } catch (e) {
      setState(() {
        _isLoadingFeedbacks = false;
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error loading feedback: $e')),
      );
    }
  }

  Future<void> _loadRedFlags() async {
    try {
      final redFlags = await ApiService.getProjectRedFlags(widget.project.id);
      setState(() {
        _redFlags = redFlags;
        _isLoadingRedFlags = false;
      });
    } catch (e) {
      setState(() {
        _isLoadingRedFlags = false;
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error loading red flags: $e')),
      );
    }
  }

  Color _getStatusColor() {
    switch (widget.project.status.toLowerCase()) {
      case 'ongoing':
        return Colors.orange;
      case 'completed':
        return Colors.green;
      case 'tendered':
        return Colors.blue;
      case 'pending approval':
        return Colors.grey;
      default:
        return Colors.blue;
    }
  }

  IconData _getStatusIcon() {
    switch (widget.project.status.toLowerCase()) {
      case 'ongoing':
        return Icons.construction;
      case 'completed':
        return Icons.check_circle;
      case 'tendered':
        return Icons.gavel;
      case 'pending approval':
        return Icons.pending;
      default:
        return Icons.location_on;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: NestedScrollView(
        headerSliverBuilder: (context, innerBoxIsScrolled) {
          return [
            SliverAppBar(
              expandedHeight: 250,
              floating: false,
              pinned: true,
              backgroundColor: const Color(0xFF1E3A8A),
              flexibleSpace: FlexibleSpaceBar(
                title: Text(
                  widget.project.projectName,
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.bold,
                    fontSize: 16,
                  ),
                ),
                background: Container(
                  decoration: const BoxDecoration(
                    gradient: LinearGradient(
                      begin: Alignment.topLeft,
                      end: Alignment.bottomRight,
                      colors: [Color(0xFF1E3A8A), Color(0xFF3B82F6), Color(0xFF60A5FA)],
                    ),
                  ),
                  child: Stack(
                    children: [
                      Positioned(
                        top: 20,
                        right: 20,
                        child: Container(
                          padding: const EdgeInsets.all(12),
                          decoration: BoxDecoration(
                            color: Colors.white.withOpacity(0.2),
                            borderRadius: BorderRadius.circular(12),
                          ),
                          child: Icon(
                            _getStatusIcon(),
                            size: 32,
                            color: Colors.white,
                          ),
                        ),
                      ),
                      Positioned(
                        bottom: 20,
                        left: 20,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Container(
                              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                              decoration: BoxDecoration(
                                color: _getStatusColor(),
                                borderRadius: BorderRadius.circular(20),
                              ),
                              child: Text(
                                widget.project.status,
                                style: const TextStyle(
                                  color: Colors.white,
                                  fontWeight: FontWeight.bold,
                                  fontSize: 12,
                                ),
                              ),
                            ),
                            if (widget.project.budget != null) ...[
                              const SizedBox(height: 8),
                              Container(
                                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                                decoration: BoxDecoration(
                                  color: Colors.white.withOpacity(0.2),
                                  borderRadius: BorderRadius.circular(20),
                                ),
                                child: Text(
                                  'Budget: ${widget.project.budget}',
                                  style: const TextStyle(
                                    color: Colors.white,
                                    fontWeight: FontWeight.bold,
                                    fontSize: 12,
                                  ),
                                ),
                              ),
                            ],
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ];
        },
        body: Column(
          children: [
            // Project details cards
            Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                children: [
                  // Description card
                  if (widget.project.description != null)
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(16),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              children: [
                                Icon(Icons.description, color: const Color(0xFF1E3A8A), size: 20),
                                const SizedBox(width: 8),
                                const Text(
                                  'Description',
                                  style: TextStyle(
                                    fontSize: 16,
                                    fontWeight: FontWeight.bold,
                                    color: Color(0xFF1E3A8A),
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 12),
                            Text(
                              widget.project.description!,
                              style: const TextStyle(fontSize: 14, height: 1.5),
                            ),
                          ],
                        ),
                      ),
                    ),
                  
                  const SizedBox(height: 12),
                  
                  // Project details grid
                  Row(
                    children: [
                      Expanded(
                        child: _buildInfoCard(
                          'Location',
                          Icons.location_on,
                          widget.project.projectLocation ?? 'Not specified',
                          Colors.blue,
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: _buildInfoCard(
                          'Department',
                          Icons.business,
                          widget.project.department ?? 'Not specified',
                          Colors.green,
                        ),
                      ),
                    ],
                  ),
                  
                  const SizedBox(height: 12),
                  
                  Row(
                    children: [
                      Expanded(
                        child: _buildInfoCard(
                          'Contractor',
                          Icons.person,
                          widget.project.contractorName ?? 'Not specified',
                          Colors.orange,
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: _buildInfoCard(
                          'Budget',
                          Icons.attach_money,
                          widget.project.budget ?? 'Not specified',
                          Colors.purple,
                        ),
                      ),
                    ],
                  ),
                  
                  if (widget.project.startDate != null || widget.project.endDate != null) ...[
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        if (widget.project.startDate != null)
                          Expanded(
                            child: _buildInfoCard(
                              'Start Date',
                              Icons.play_arrow,
                              '${widget.project.startDate!.day}/${widget.project.startDate!.month}/${widget.project.startDate!.year}',
                              Colors.teal,
                            ),
                          ),
                        if (widget.project.startDate != null && widget.project.endDate != null)
                          const SizedBox(width: 12),
                        if (widget.project.endDate != null)
                          Expanded(
                            child: _buildInfoCard(
                              'End Date',
                              Icons.stop,
                              '${widget.project.endDate!.day}/${widget.project.endDate!.month}/${widget.project.endDate!.year}',
                              Colors.red,
                            ),
                          ),
                      ],
                    ),
                  ],
                ],
              ),
            ),
            
            // Tab bar
            Container(
              decoration: BoxDecoration(
                color: Colors.white,
                boxShadow: [
                  BoxShadow(
                    color: Colors.grey.withOpacity(0.1),
                    blurRadius: 4,
                    offset: const Offset(0, 2),
                  ),
                ],
              ),
              child: TabBar(
                controller: _tabController,
                labelColor: const Color(0xFF1E3A8A),
                unselectedLabelColor: Colors.grey,
                indicatorColor: const Color(0xFF1E3A8A),
                indicatorWeight: 3,
                labelStyle: const TextStyle(fontWeight: FontWeight.bold),
                tabs: const [
                  Tab(
                    icon: Icon(Icons.analytics, size: 20),
                    text: 'AI Analysis',
                  ),
                  Tab(
                    icon: Icon(Icons.comment, size: 20),
                    text: 'Feedback',
                  ),
                  Tab(
                    icon: Icon(Icons.add_circle, size: 20),
                    text: 'Submit',
                  ),
                ],
              ),
            ),
            
            // Tab content
            Expanded(
              child: TabBarView(
                controller: _tabController,
                children: [
                  _buildAIAnalysisTab(),
                  _buildFeedbackTab(),
                  _buildSubmitTab(),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoCard(String title, IconData icon, String value, Color color) {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(6),
                  decoration: BoxDecoration(
                    color: color.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(6),
                  ),
                  child: Icon(icon, color: color, size: 16),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    title,
                    style: const TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w600,
                      color: Colors.grey,
                    ),
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(
              value,
              style: const TextStyle(
                fontSize: 14,
                fontWeight: FontWeight.bold,
                color: Color(0xFF1E3A8A),
              ),
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildDetailRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 100,
            child: Text(
              '$label:',
              style: const TextStyle(
                fontWeight: FontWeight.w600,
                color: Colors.grey,
              ),
            ),
          ),
          Expanded(
            child: Text(
              value,
              style: const TextStyle(fontSize: 14),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildAIAnalysisTab() {
    if (_isLoadingRedFlags) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_redFlags.isEmpty) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.check_circle,
              size: 64,
              color: Colors.green,
            ),
            SizedBox(height: 16),
            Text(
              'No AI Red Flags Detected',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
                color: Colors.green,
              ),
            ),
            SizedBox(height: 8),
            Text(
              'This project appears to be clean based on AI analysis.',
              style: TextStyle(color: Colors.grey),
            ),
          ],
        ),
      );
    }

    return ListView.builder(
      padding: const EdgeInsets.all(16),
      itemCount: _redFlags.length,
      itemBuilder: (context, index) {
        return RedFlagCard(redFlag: _redFlags[index]);
      },
    );
  }

  Widget _buildFeedbackTab() {
    if (_isLoadingFeedbacks) {
      return const Center(child: CircularProgressIndicator());
    }

    return Column(
      children: [
        // Feedback form
        Container(
          padding: const EdgeInsets.all(16),
          child: FeedbackForm(
            projectId: widget.project.id,
            onFeedbackSubmitted: () {
              _loadFeedbacks();
            },
          ),
        ),
        
        const Divider(),
        
        // Feedback list
        Expanded(
          child: _feedbacks.isEmpty
              ? const Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Icon(
                        Icons.comment_outlined,
                        size: 64,
                        color: Colors.grey,
                      ),
                      SizedBox(height: 16),
                      Text(
                        'No feedback yet',
                        style: TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                          color: Colors.grey,
                        ),
                      ),
                      SizedBox(height: 8),
                      Text(
                        'Be the first to share your feedback!',
                        style: TextStyle(color: Colors.grey),
                      ),
                    ],
                  ),
                )
              : ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: _feedbacks.length,
                  itemBuilder: (context, index) {
                    return _buildFeedbackCard(_feedbacks[index]);
                  },
                ),
        ),
      ],
    );
  }

  Widget _buildSubmitTab() {
    return const Center(
      child: Padding(
        padding: EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.add_circle_outline,
              size: 64,
              color: Color(0xFF1E3A8A),
            ),
            SizedBox(height: 16),
            Text(
              'Submit New Project',
              style: TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: Color(0xFF1E3A8A),
              ),
            ),
            SizedBox(height: 8),
            Text(
              'Help us track more government projects by submitting new ones you discover.',
              textAlign: TextAlign.center,
              style: TextStyle(color: Colors.grey),
            ),
            SizedBox(height: 24),
            Text(
              'Coming Soon!',
              style: TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
                color: Colors.orange,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildFeedbackCard(UserFeedback feedback) {
    Color ratingColor;
    IconData ratingIcon;
    
    switch (feedback.rating.toLowerCase()) {
      case 'good':
        ratingColor = Colors.green;
        ratingIcon = Icons.thumb_up;
        break;
      case 'average':
        ratingColor = Colors.orange;
        ratingIcon = Icons.thumbs_up_down;
        break;
      case 'poor':
        ratingColor = Colors.red;
        ratingIcon = Icons.thumb_down;
        break;
      default:
        ratingColor = Colors.grey;
        ratingIcon = Icons.help;
    }

    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(ratingIcon, color: ratingColor, size: 20),
                const SizedBox(width: 8),
                Text(
                  feedback.rating.toUpperCase(),
                  style: TextStyle(
                    fontWeight: FontWeight.bold,
                    color: ratingColor,
                  ),
                ),
                const Spacer(),
                Text(
                  _formatDate(feedback.timestamp),
                  style: const TextStyle(
                    color: Colors.grey,
                    fontSize: 12,
                  ),
                ),
              ],
            ),
            
            if (feedback.comment != null && feedback.comment!.isNotEmpty) ...[
              const SizedBox(height: 8),
              Text(feedback.comment!),
            ],
            
            if (feedback.photoUrl != null && feedback.photoUrl!.isNotEmpty) ...[
              const SizedBox(height: 12),
              ClipRRect(
                borderRadius: BorderRadius.circular(8),
                child: CachedNetworkImage(
                  imageUrl: feedback.photoUrl!,
                  width: double.infinity,
                  height: 200,
                  fit: BoxFit.cover,
                  placeholder: (context, url) => Container(
                    height: 200,
                    color: Colors.grey[200],
                    child: const Center(child: CircularProgressIndicator()),
                  ),
                  errorWidget: (context, url, error) => Container(
                    height: 200,
                    color: Colors.grey[200],
                    child: const Icon(Icons.error),
                  ),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  String _formatDate(DateTime date) {
    final now = DateTime.now();
    final difference = now.difference(date);
    
    if (difference.inDays > 0) {
      return '${difference.inDays} day${difference.inDays == 1 ? '' : 's'} ago';
    } else if (difference.inHours > 0) {
      return '${difference.inHours} hour${difference.inHours == 1 ? '' : 's'} ago';
    } else {
      return 'Just now';
    }
  }
}
