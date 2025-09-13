import 'package:flutter/material.dart';
import '../models/project.dart';

class ProjectMarker extends StatelessWidget {
  final Project project;
  final VoidCallback onTap;

  const ProjectMarker({
    super.key,
    required this.project,
    required this.onTap,
  });

  Color _getStatusColor() {
    switch (project.status.toLowerCase()) {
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
    switch (project.status.toLowerCase()) {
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
    final statusColor = _getStatusColor();
    final statusIcon = _getStatusIcon();

    return GestureDetector(
      onTap: onTap,
      child: Container(
        width: 50,
        height: 50,
        decoration: BoxDecoration(
          color: statusColor,
          shape: BoxShape.circle,
          border: Border.all(color: Colors.white, width: 3),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withOpacity(0.3),
              blurRadius: 8,
              offset: const Offset(0, 4),
            ),
          ],
        ),
        child: Stack(
          children: [
            Center(
              child: Icon(
                statusIcon,
                color: Colors.white,
                size: 24,
              ),
            ),
            // Pulse animation effect
            Positioned.fill(
              child: Container(
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  border: Border.all(
                    color: statusColor.withOpacity(0.3),
                    width: 2,
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
