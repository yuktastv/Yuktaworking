import {Composition} from 'remotion';
import {MyComp} from './MyComp';
import {IntentLea} from './IntentLea';

export const RemotionRoot: React.FC = () => {
	return (
		<>
			<Composition
				id="IntentLea"
				component={IntentLea}
				durationInFrames={900}
				width={1920}
				height={1080}
				fps={30}
				defaultProps={{}}
			/>
			<Composition
				id="MyComp"
				component={MyComp}
				durationInFrames={150}
				width={1920}
				height={1080}
				fps={30}
				defaultProps={{}}
			/>
		</>
	);
};
