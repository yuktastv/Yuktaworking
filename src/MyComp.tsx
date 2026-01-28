import {
	AbsoluteFill,
	interpolate,
	spring,
	useCurrentFrame,
	useVideoConfig,
	Sequence,
} from 'remotion';

export const MyComp: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();

	// Title animation - scale and fade in
	const titleScale = spring({
		fps,
		frame,
		config: {
			damping: 200,
		},
	});

	const titleOpacity = interpolate(frame, [0, 20], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});

	// Subtitle animation - slides up from below
	const subtitleY = interpolate(frame, [30, 60], [50, 0], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});

	const subtitleOpacity = interpolate(frame, [30, 50], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});

	// Background gradient rotation
	const gradientRotation = interpolate(frame, [0, 150], [0, 360], {
		extrapolateRight: 'clamp',
	});

	return (
		<AbsoluteFill
			style={{
				background: `linear-gradient(${gradientRotation}deg, #667eea 0%, #764ba2 50%, #f093fb 100%)`,
				justifyContent: 'center',
				alignItems: 'center',
			}}
		>
			{/* Main title */}
			<AbsoluteFill
				style={{
					justifyContent: 'center',
					alignItems: 'center',
				}}
			>
				<div
					style={{
						fontSize: 120,
						fontFamily: 'Arial, sans-serif',
						fontWeight: 'bold',
						color: 'white',
						textShadow: '4px 4px 8px rgba(0,0,0,0.3)',
						transform: `scale(${titleScale})`,
						opacity: titleOpacity,
					}}
				>
					Welcome to Remotion
				</div>
			</AbsoluteFill>

			{/* Subtitle */}
			<Sequence from={30}>
				<AbsoluteFill
					style={{
						justifyContent: 'center',
						alignItems: 'center',
						marginTop: 200,
					}}
				>
					<div
						style={{
							fontSize: 48,
							fontFamily: 'Arial, sans-serif',
							color: 'white',
							textShadow: '2px 2px 4px rgba(0,0,0,0.3)',
							transform: `translateY(${subtitleY}px)`,
							opacity: subtitleOpacity,
						}}
					>
						Create videos with React
					</div>
				</AbsoluteFill>
			</Sequence>

			{/* Animated circles */}
			<Sequence from={60}>
				<AnimatedCircles />
			</Sequence>
		</AbsoluteFill>
	);
};

const AnimatedCircles: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();

	const circles = [0, 1, 2, 3, 4].map((i) => {
		const delay = i * 5;
		const scale = spring({
			fps,
			frame: frame - delay,
			config: {
				damping: 100,
			},
		});

		const x = interpolate(frame - delay, [0, 90], [-200 + i * 100, 200 - i * 50], {
			extrapolateLeft: 'clamp',
			extrapolateRight: 'clamp',
		});

		return (
			<div
				key={i}
				style={{
					position: 'absolute',
					width: 80,
					height: 80,
					borderRadius: '50%',
					background: `rgba(255, 255, 255, ${0.3 - i * 0.05})`,
					transform: `scale(${scale}) translateX(${x}px)`,
					top: 700 + i * 30,
					left: 960 - 40,
				}}
			/>
		);
	});

	return <>{circles}</>;
};
