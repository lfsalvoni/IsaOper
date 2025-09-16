#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Comprobante
# Ubicación:		Cmp
# Descripción: 		Administra Comprobantes
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Cmp::Comprobantes;
use strict;

use Std::Config;
use Cmp::Config;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;
use Ope::Documento;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_empresa		= shift;
	my $cod_provee		= shift;
	my $tipo_comp		= shift;
	my $nro_comp		= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_empresa ne "" or
		$cod_provee ne "" or
		$tipo_comp ne "" or
		$nro_comp ne ""
		) {
		$object->getDatosComprobante($id_empresa, $cod_provee, $tipo_comp, $nro_comp );
	}
	else {
		$object->inicializoComprobante();
	}

	return $object;
}

sub getDatosComprobante {
	my $object		= shift;
	my $id_empresa	= shift;
	my $cod_provee	= shift;
	my $tipo_comp	= shift;
	my $nro_comp	= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT c.*, e.id_sucursal, e.empresa_base ";
	$queryst.=" FROM cmp_comprobantes c , cmp_empresas e ";
	$queryst.=" WHERE c.id_empresa = " . $id_empresa . " ";
	$queryst.=" AND cod_provee = '" . $cod_provee . "' ";
	$queryst.=" AND tipo_comp = '" . $tipo_comp . "' ";
	$queryst.=" AND nro_comp = '" . $nro_comp . "' ";
	$queryst.=" AND c.id_empresa = e.id_empresa";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Comprobante.pm --> INFO DEL COMPROBANTE ESCANEADO ---> ' . $queryst . ' <br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_empresa',		$query_rec->{'id_empresa'} );
	$object->setProperty('id_sucursal',		$query_rec->{'id_sucursal'} );
	$object->setProperty('cod_provee', 	  	$query_rec->{'cod_provee'} );
	$object->setProperty('tipo_comp', 	  	$query_rec->{'tipo_comp'} );
	$object->setProperty('nro_comp', 	  	$query_rec->{'nro_comp'} );
	$object->setProperty('CUIT', 			$query_rec->{'CUIT'} );
	$object->setProperty('id_imagen', 	  	$query_rec->{'id_imagen'} );
	$object->setProperty('fecha_vto',  		$query_rec->{'fecha_vto'} );
	$object->setProperty('fecha_recep',  	$query_rec->{'fecha_recep'} );
	$object->setProperty('provee_nombre',  	$query_rec->{'provee_nombre'} );
	$object->setProperty('empresa_base',  	$query_rec->{'empresa_base'} );
	$object->setProperty('notas',  			$query_rec->{'notas'} );
		
	
	
	if ( $object->getProperty('id_empresa') ne '14')
	{
		### reviso si el comprobante esta imputado. 
		my $query      = Std::Query->new( $object->{'CONEXION'} );
	
		my $queryst="";
		$queryst.=" SELECT 'Y' as existe ";
		$queryst.=" FROM  [" . $object->getProperty('empresa_base') . "].dbo.CPA04 " ;
		$queryst.=" WHERE COD_PROVEE = '" . $object->getProperty('cod_provee') . "' ";
		$queryst.=" AND T_COMP = '" . $object->getProperty('tipo_comp') . "' ";
		$queryst.=" AND N_COMP = '" . $object->getProperty('nro_comp') . "' ";
		
		$Std::Config::debugging_digikol->ShowOnDebug('Comprobante.pm --> INFO DEL COMPROBANTE EN LA BASE DE TANGO ---> ' . $queryst . ' <br>');
		my $query_rec = $query->queryrecord($queryst);
		
		if ( $query_rec->{'existe'})
		{
			$object->setProperty('estado_comprobante',  'cargado' );
		} else 
		{
			$object->setProperty('estado_comprobante',  'nocargado' );
		}
	} else {
		$object->setProperty('estado_comprobante',  '' );
	}	

	return 1;
}
 sub insert ()
{
	my $object	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	
	my $result 			= "";
	
	my $queryst = " INSERT INTO isa_comprobantes.dbo.cmp_comprobantes
								([id_empresa]
								,[cod_provee]
								,[provee_nombre]
								,[CUIT]
								,[tipo_comp]
								,[nro_comp]
								,[fecha_vto]
								,[fecha_recep]
								,[id_imagen]
								,[notas])
							VALUES	( ";
	$queryst .=  			$object->getProperty('id_empresa') . " , "	;					
	$queryst .=  " '" .  	$object->getProperty('cod_provee') . "'  , "	;											
    $queryst .=  " '" .  	$object->getProperty('provee_nombre') . "'  , "	;											
	$queryst .=  " '" .  	$object->getProperty('CUIT') . "'  , "	;												 
    $queryst .=  " '" .  	$object->getProperty('tipo_comp') . "'  , "	;												 
	$queryst .=  " '" .  	$object->getProperty('nro_comp') . "'  , "	;	
	$queryst .=  " convert(date, '" 	. 	$object->getProperty('fecha_vto') . "', 103) " . " , "	;	
	$queryst .=  " convert(date, GETDATE()) , "	;	
	$queryst .=  " '" .  	$object->getProperty('id_imagen') . "'  , "	;	
	$queryst .=  "' ' ) "	;		
    $Std::Config::debugging_digikol->ShowOnDebug('gen insert en base comprobantes: ' . $queryst . " --- "  . '<br>');
	$result = $query->ejecutatran($queryst);    

	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No pudo insertarse el comprobante. Comunicarse con la administración!!.<br>');
		$query->rollbacktran(); 
	} else 
	{
		$query->committran(); 
	}
	
	return $result;
	  
}
sub GetComprobanteISA
{
	my $object		= shift;
	my $id_imagen	= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT tipo_comp, nro_comp , e.id_sucursal, cod_provee , e.id_empresa ";
	$queryst.=" FROM cmp_comprobantes c , cmp_empresas e";
	$queryst.=" WHERE 1 = 1 "; 
	$queryst.="   AND c.id_empresa = e.id_empresa ";
	$queryst.="   AND c.id_imagen  = '" . $id_imagen . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Consulta Imagen en BASE Comprobantes ---> ' . $queryst . ' <br>');
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# retorno esos valores.
	#=======================================
	return ( $query_rec->{'tipo_comp'}, $query_rec->{'nro_comp'}, $query_rec->{'id_sucursal'}, 
				$query_rec->{'cod_provee'},
				$query_rec->{'id_empresa'}
				);
	
}

sub listoComprobantes {
	my $object      	= shift;
	my $id_empresa		= shift;
	my $id_imagen		= shift;
	my $cod_provee		= shift;
	my $provee_nombre	= shift;
	my $cuit			= shift;
	my $tipo_comp		= shift;
	my $nro_comp		= shift;
	my $salida			= shift;
	my $fecha_recep_desde = shift;
	my $fecha_recep_hasta = shift;
	my $fecha_emis_desde = shift;
	my $fecha_emis_hasta = shift;
	my $permiso_baja	= shift;
	my $estado_comp		= shift;

	my $queryst="";

	$queryst.=" SELECT c.*, e.empresa_nombre as empresa ";
	$queryst.=" FROM cmp_comprobantes c, cmp_empresas e ";
	$queryst.=" WHERE 1=1  ";
	$queryst.=" AND c.id_empresa = e.id_empresa" ;
	# armo where con parametros
    if ($cod_provee  ne "") {
			$queryst.="  AND cod_provee like  '" . $cod_provee   . "%' ";
	}
    if ($provee_nombre  ne "") {
			$queryst.="  AND provee_nombre like '%" . $provee_nombre   . "%' ";
	}
    if ($id_empresa  ne "") {
			$queryst.="  AND c.id_empresa =   '" . $id_empresa   . "' ";
	}
	if ($id_imagen  ne "") {
			$queryst.="  AND c.id_imagen =   '" . $id_imagen   . "' ";
	}
    if ($cuit  ne "") {
			$queryst.="  AND CUIT = '" . $cuit   . "' ";
	}
    if ($tipo_comp  ne "") {
			$queryst.="  AND tipo_comp IN  (";
			my @array_t_comp = split(',', $tipo_comp);
				my $first = 1;
				my $sep = ',';
				for ( my $i = 0; $i< @array_t_comp ; $i++)
				{
					if ( !$first) {
						$queryst.= $sep . " '" . $array_t_comp[$i] . "' ";	
					}else{
						$queryst.= " '" . $array_t_comp[$i] . "' ";
						$first = 0;	
					}
				} 	
				$queryst.=" ) ";
	
	}
    if ($nro_comp  ne "") {
			$queryst.="  AND nro_comp =   '" . $nro_comp   . "' ";
	}
    if ($fecha_recep_desde ne "")
	{
		 my $fecha_recep_desde_fmt= Std::Fecha->new($fecha_recep_desde);
		 if ($fecha_recep_desde_fmt->esValida())
			 	{$queryst.="  AND fecha_recep >= '" . $fecha_recep_desde_fmt->getFecha('DB') . "' ";}			
	}

	if ($fecha_recep_hasta ne "")
		{
			 my $fecha_recep_hasta_fmt= Std::Fecha->new($fecha_recep_hasta);
			 if ($fecha_recep_hasta_fmt->esValida())
				 	{$queryst.="  AND fecha_recep <= '" . $fecha_recep_hasta_fmt->getFecha('DB') . "' ";}			
		}
	if ($fecha_emis_desde ne "")
	{
		 my $fecha_emis_desde_fmt= Std::Fecha->new($fecha_emis_desde);
		 if ($fecha_emis_desde_fmt->esValida())
			 	{$queryst.="  AND fecha_vto >= '" . $fecha_emis_desde_fmt->getFecha('DB') . "' ";}			
	}

	if ($fecha_emis_hasta ne "")
		{
			 my $fecha_emis_hasta_fmt= Std::Fecha->new($fecha_emis_hasta);
			 if ($fecha_emis_hasta_fmt->esValida())
				 	{$queryst.="  AND fecha_vto <= '" . $fecha_emis_hasta_fmt->getFecha('DB') . "' ";}			
		}	
	
	$queryst.=" ORDER BY id_empresa, provee_nombre ";	
	$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes : ' . $queryst . ' <br>');
	my $querycomprobantes	= Std::Query->new( $object->{'CONEXION'} );
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();
	my $comprobanteaux = "";

	my $listado_html	="";

	if ( $salida ne 'EX')
	{	
		$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";

		#==== Header de la Columna Code_Provee
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_empresa');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Empresa');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Code_Provee
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		#==== Header de la Columna CUIT
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cuit');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','CUIT');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		#==== Header de la Columna Tipo Comp
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tcomp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Comprobante');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Fecha Recep
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_recep');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha Emisión');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Imagen
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_imagen');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Imagen.');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Notas
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_notas');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Notas');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		$listado_html .= "</tr>\n";
		
	}
	
	my $ind_comp = 0;
	my $arreglo_listado;
	
	for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	{

		
				
			$comprobanteaux = Cmp::Comprobantes->new( $object->{'CONEXION'} ,$arreglocomprobantes->[$x_comprobantes]{'id_empresa'},
												$arreglocomprobantes->[$x_comprobantes]{'cod_provee'},
												$arreglocomprobantes->[$x_comprobantes]{'tipo_comp'},
												$arreglocomprobantes->[$x_comprobantes]{'nro_comp'});
												
			$Std::Config::debugging_digikol->ShowOnDebug('estado comprobante : ' 		. $estado_comp . ' <br>');	
			$Std::Config::debugging_digikol->ShowOnDebug('estado comprobante base  : ' 	. $comprobanteaux->getProperty('estado_comprobante')  . ' <br>');				
												
			if (	$estado_comp eq $comprobanteaux->getProperty('estado_comprobante') || !$estado_comp ) 
			{
												
			
				if ( $salida eq 'EX' )
				{
					$arreglo_listado->[$ind_comp]{'empresa'} 		= $arreglocomprobantes->[$x_comprobantes]{'empresa'};
					$arreglo_listado->[$ind_comp]{'cod_provee'} 	= $comprobanteaux->getProperty('cod_provee');
					$arreglo_listado->[$ind_comp]{'provee_nombre'}	= $comprobanteaux->getProperty('provee_nombre');
					$arreglo_listado->[$ind_comp]{'tipo_comp'}		= $comprobanteaux->getProperty('tipo_comp');
					$arreglo_listado->[$ind_comp]{'CUIT'}			= $comprobanteaux->getProperty('CUIT');
					$arreglo_listado->[$ind_comp]{'nro_comp'}		= $comprobanteaux->getProperty('nro_comp');
					$arreglo_listado->[$ind_comp]{'fecha_vto'}		= $comprobanteaux->getProperty('fecha_vto');
					$arreglo_listado->[$ind_comp]{'id_imagen'}		= $comprobanteaux->getProperty('id_imagen');
					$arreglo_listado->[$ind_comp]{'notas'}			= $comprobanteaux->getProperty('notas');
					
					$ind_comp++;
				
				
				} else {
			
					$listado_html .= "<tr>\n";									
					#==== Detalle de la Columna Empresa
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','empresa_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'empresa'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				
					#==== Cod Proveedor
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','provee_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content',$comprobanteaux->getProperty('provee_nombre') 
												. " (" . $comprobanteaux->getProperty('cod_provee')
												. ")" );
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
							
					#==== Detalle de la Columna CUIT
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','cuit_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$comprobanteaux->getProperty('CUIT'));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Tipo Comprobante
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','comp_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content',$comprobanteaux->getProperty('tipo_comp') . 
										" . "  . $comprobanteaux->getProperty('nro_comp'));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
							
					#==== Detalle de la Columna Fecha Recepción
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','cuit_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$comprobanteaux->getProperty('fecha_vto'));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Imagen
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','imagen_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$comprobanteaux->getProperty('id_imagen'));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Notas
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','imagen_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$comprobanteaux->getProperty('notas'));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#$listado_html.="	<td>\n";
					
					#==== Detalle de la Columna Acciones
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','acciones_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$Std::Config::debugging_digikol->ShowOnDebug('Permiso Baja: ' . $permiso_baja . '<br>');
					$tag->setproperty('content',$comprobanteaux->getBotonera($permiso_baja));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					
					$listado_html.="	</td>\n";
					$listado_html .= "</tr>\n";	

				 } ### excel o pantalla 
			} ### imprime o no	 
		
	}	  ### fin for comprobantes 

		
	if ( $salida eq 'EX'){
		
		$listado_html = &imprimoComprobantesExcel($arreglo_listado, $ind_comp);
	} else {
		$listado_html .= "</table>\n";	
	}	
	
	my $retorno = ""; 
	if ($cantcomprobantes == 0)
		{$retorno = "No hay comprobantes.";}
	else
		{$retorno = $listado_html;}

	return $retorno;
}

sub getBotonera 
{
	my $object 			= shift;
	my $permiso_baja 	= shift;

	my $txt_botonera="";
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	$tagimgview->setproperty('alt','Ver Imagen');
		
	### Seteo imagen para el boton Ver Inhabilitado
	my $tagimgviewinhab 	= Std::HTMLObject->new();
	$tagimgviewinhab->setproperty('tipo','img');
	$tagimgviewinhab->setproperty('name','img_view');
	$tagimgviewinhab->setproperty('alt','No hay imagen cargada');
	
	### Seteo imagen para el boton descartar
	my $tagimgdescartar	= Std::HTMLObject->new();
	$tagimgdescartar->setproperty('tipo','img');
	$tagimgdescartar->setproperty('name','img_descartar');
	$tagimgdescartar->setproperty('alt','Borrar este comprobante');

	### Seteo imagen para el boton descartar Inhabilitado
	my $tagimgdescartarinhab	= Std::HTMLObject->new();
	$tagimgdescartarinhab->setproperty('tipo','img');
	$tagimgdescartarinhab->setproperty('name','img_descartarinhab');
	$tagimgdescartarinhab->setproperty('alt','No se puede borrar este comprobante');
	
	### Seteo imagen para el boton Editar cotización
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Comprobante');

	### Seteo imagen para el boton Editar Inhabilitado
	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit');
	$tagimgeditinhab->setproperty('alt','No se puede editar el comprobante');

	my $atributos=undef;
	$atributos->{'height'}='25';
	$atributos->{'border'}='0';
	$tagimgview->setproperty('src',		$Std::Theme::botonfacturaasociadaOC);
	$tagimgviewinhab->setproperty('src',$Std::Theme::botonfacturaasociadaOCinhab);
	$tagimgdescartar->setproperty('src',$Std::Theme::botondescartar);
	$tagimgdescartarinhab->setproperty('src',$Std::Theme::botondescartarinhab);
	$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
	$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarinhab);
		
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgviewinhab->setproperty('atributos',$atributos);
	$tagimgdescartar->setproperty('atributos',$atributos);
	$tagimgdescartarinhab->setproperty('atributos',$atributos);
	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
			
	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	my $link_href;
	my $path;
	if ( $object->getProperty('id_sucursal') eq 1 )
	{
		my $new_path = Ope::Documento->getImgRouteView($object->getProperty('id_imagen'));
		$linktag->setproperty('href',  $new_path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 2)
	{
		$link_href = $Cmp::Config::dirimagenes_uk . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uk . '/' . $object->getProperty('id_imagen') . '.' . $Cmp::Config::ext_img_web;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 3)
	{
		$link_href = $Cmp::Config::dirimagenes_uy . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uy . '/' . $object->getProperty('id_imagen') . '.' . $Cmp::Config::ext_img_web;
		}
		$linktag->setproperty('href',  $path ) ;
	} elsif 	( $object->getProperty('id_sucursal') eq 4)
	{
		$link_href = $Cmp::Config::dirimagenes_ch . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_ch . '/' . $object->getProperty('id_imagen') . '.' . $Cmp::Config::ext_img_web;
		}
		$linktag->setproperty('href',  $path ) ;
	} elsif 	( $object->getProperty('id_sucursal') eq 5)
	{
		$link_href = $Cmp::Config::dirimagenes_idx . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_idx . '/' . $object->getProperty('id_imagen') . '.' . $Cmp::Config::ext_img_web;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 6)
	{
		$link_href = $Cmp::Config::dirimagenes_uy . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uy . '/' . $object->getProperty('id_imagen') . '.' . $Cmp::Config::ext_img_web;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 7)
	{
		my $new_path = Ope::Documento->getImgRouteView($object->getProperty('id_imagen'));
		$linktag->setproperty('href',  $new_path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 8)
	{
		$link_href = $Cmp::Config::dirimagenes_uy . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::dirimagenes_uy . '/' . $object->getProperty('id_imagen') . '.' . $Cmp::Config::ext_img_web;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 9)
	{
		$link_href = $Cmp::Config::dirimagenes_isb . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_isb . '/' . $object->getProperty('id_imagen') . '.' . $Cmp::Config::ext_img_web;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 10)
	{
		$link_href = $Cmp::Config::dirimagenes_ush . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} 
		$linktag->setproperty('href',  $path ) ;
	}
	
	else {
  
		my $new_path = Ope::Documento->getImgRouteView($object->getProperty('id_imagen'));
		$linktag->setproperty('href',  $new_path ) ;
	}
	##$linktag->setproperty('href',  $Cmp::Config::dirimagenes . "/" . $object->getProperty('id_imagen') .
	##							"." . $Cmp::Config::ext_img ) ;
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$atributos->{'target'}='_blank';
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','view');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  ( $object->getProperty('id_imagen')  )
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgviewinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
		# Armo celda de Descarte (Solo si ya fue proformada.)
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdescartar');
	$linktag->setproperty('href', "javascript:confirmaurl('¿Confirma borrar este comprobante " . 
									$object->getProperty('tipo_comp') . "." . 
									$object->getProperty('nro_comp') . "?' ,'" . 
									$Cmp::Config::cgiabmcomprobantes . "?action=borrar" .
									"&id_empresa=" . $object->getProperty('id_empresa') . 
									"&cod_provee=" . $object->getProperty('cod_provee') . 
									"&tipo_comp=" . $object->getProperty('tipo_comp') . 
									"&nro_comp=" . $object->getProperty('nro_comp') . 
									"');");
	$linktag->setproperty('content',$tagimgdescartar->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','borrar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$Std::Config::debugging_digikol->ShowOnDebug('Permiso en getBotonera: ' . $permiso_baja . '<br>');
	
	## Verifico la existencia de preliquidaciones.....
	my $query		= Std::Query->new( $object->{'CONEXION'});
	my $op_tiene_imagen_asoc = $query->queryrecord( " SELECT distinct 'Y' as tiene FROM isa_operaciones_imagenes " 
														." WHERE id_imagen = '" . $object->getProperty('id_imagen') . "' " );
	$Std::Config::debugging_digikol->ShowOnDebug('Tiene Imagen asociada en ISA : ' . $op_tiene_imagen_asoc->{'tiene'} . '  <br>');    
	 
	if  ( $permiso_baja eq '1' and !$op_tiene_imagen_asoc->{'tiene'})
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgdescartarinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkeditar');
	$linktag->setproperty('href', $Cmp::Config::cgiabmcomprobantes . "?action=edit" .
									"&id_empresa=" . $object->getProperty('id_empresa') . 
									"&cod_provee=" . $object->getProperty('cod_provee') . 
									"&tipo_comp=" . $object->getProperty('tipo_comp') . 
									"&nro_comp=" . $object->getProperty('nro_comp'));
	$linktag->setproperty('content',$tagimgedit->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','editar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	## -- Siempre se puede editar la cabecera de las operaciones!. -- MMQ 28102011
	if  ( $object->getProperty('estado_comprobante') eq 'nocargado' )
	{
		$tag->setproperty('content',$linktag->gethtml());
	}
	else
		{$tag->setproperty('content',$tagimgeditinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub borrarComprobante {
	my $object	= shift;
	
	
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE cmp_comprobantes";
	$txtconsulta .= " WHERE id_empresa 	= " . $object->getProperty('id_empresa');
	$txtconsulta .= " AND cod_provee 	= '" . $object->getProperty('cod_provee') 	. "' ";
	$txtconsulta .= " AND tipo_comp 	= '" . $object->getProperty('tipo_comp')	. "' ";
	$txtconsulta .= " AND nro_comp 		= '" . $object->getProperty('nro_comp')		. "' ";
	$txtconsulta .= " AND id_imagen 	= '" . $object->getProperty('id_imagen')	. "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $txtconsulta . ' <br>');
	$query->ejecuta($txtconsulta);
	
	### Luego borro el archivo en el disco.
	my $filename = "";
	if ( $object->getProperty('id_sucursal') eq 1 )
	{
		my $new_path = Ope::Documento->getImgRoute($object->getProperty('id_imagen'));
		$filename = $Cmp::Config::dirimagenes_ar . "/" . $new_path . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	}elsif 	( $object->getProperty('id_sucursal') eq 2)
	{
		$filename =$Cmp::Config::dirimagenes_uk . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	}elsif 	( $object->getProperty('id_sucursal') eq 3)
	{
		$filename =$Cmp::Config::dirimagenes_uy . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	} elsif ( $object->getProperty('id_sucursal') eq 4)
	{
		$filename =$Cmp::Config::dirimagenes_ch . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	} elsif ( $object->getProperty('id_sucursal') eq 5)
	{
		$filename =$Cmp::Config::dirimagenes_idx . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	}elsif 	( $object->getProperty('id_sucursal') eq 6)
	{
		$filename =$Cmp::Config::dirimagenes_uy . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	}elsif 	( $object->getProperty('id_sucursal') eq 7)
	{
		my $new_path = Ope::Documento->getImgRoute($object->getProperty('id_imagen'));
		$filename =$Cmp::Config::dirimagenes_ar . "/" . $new_path . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	} elsif 	( $object->getProperty('id_sucursal') eq 8)
	{
		$filename =$Cmp::Config::dirimagenes_uy . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	} elsif 	( $object->getProperty('id_sucursal') eq 9)
	{
		$filename =$Cmp::Config::dirimagenes_isb . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	}
	elsif 	( $object->getProperty('id_sucursal') eq 10)
	{
		$filename =$Cmp::Config::dirimagenes_ush . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	}
	else {
		my $new_path = Ope::Documento->getImgRoute($object->getProperty('id_imagen'));
		$filename = $Cmp::Config::dirimagenes_ar . "/" . $new_path . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img ;
	}
	##my $filename = $Cmp::Config::dirimagenes . "/" . $object->getProperty('id_imagen') . "." . $Cmp::Config::ext_img;
	$Std::Config::debugging_digikol->ShowOnDebug('Borro Archivo: ' . $filename . ' <br>');
	unlink($filename);
	return;

}
sub actualizoComprobante()
{
	my $object			= shift;
	my $new_id_provee 	= shift;
	my $new_tipo_comp	= shift;
	my $new_nro_comp	= shift;
	my $new_notas		= shift;
	
	my $prestadoraux = Ope::Prestador->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal'), $new_id_provee);
	$prestadoraux->getDatosPrestadorTango();
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= " UPDATE cmp_comprobantes ";
	$txtconsulta .= " 		SET cod_provee 		= '" . $prestadoraux->getProperty('cod_ext_proveedor') . "' , " ;
	$txtconsulta .= " 		    provee_nombre 	= '" . $prestadoraux->getProperty('nom_provee') . "' , " ;
	$txtconsulta .= " 		    CUIT 			= '" . $prestadoraux->getProperty('n_cuit') . "' , " ;
	$txtconsulta .= " 			tipo_comp 	= '" . $new_tipo_comp . "' , " ;
	$txtconsulta .= " 			nro_comp 	= '" . $new_nro_comp . "' , " ;
	$txtconsulta .= " 			notas 		= '" . $new_notas . "' " ;
	$txtconsulta .= " WHERE id_empresa 	= " .  $object->getProperty('id_empresa');
	$txtconsulta .= " AND cod_provee 	= '" . $object->getProperty('cod_provee') 	. "' ";
	$txtconsulta .= " AND tipo_comp 	= '" . $object->getProperty('tipo_comp')	. "' ";
	$txtconsulta .= " AND nro_comp 		= '" . $object->getProperty('nro_comp')		. "' ";
	$txtconsulta .= " AND id_imagen 	= '" . $object->getProperty('id_imagen')	. "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('actualizoComprobante  --> ' . $txtconsulta . ' <br>');
	$query->ejecuta($txtconsulta);
	
	return;
}

sub imprimoComprobantesExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "Comprobantes.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Comprobantes.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cmp::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 40);
	    $worksheet->set_column(1, 1, 18);
		$worksheet->set_column(2, 2, 40);
		$worksheet->set_column(3, 3, 20);
	    $worksheet->set_column(4, 4, 13);
	    $worksheet->set_column(5, 5, 20);
		$worksheet->set_column(6, 8, 22);
		$worksheet->set_column(7, 9, 40);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		$worksheet->write($head_line, 0, 'EMPRESA', 			$header);
	    $worksheet->write($head_line, 1, 'COD_PROVEE', 			$header);
		$worksheet->write($head_line, 2, 'NOMBRE PROVEE',		$header);
		$worksheet->write($head_line, 3, 'CUIT' , 				$header);
	    $worksheet->write($head_line, 4, 'TIPO COMP', 			$header);
		$worksheet->write($head_line, 5, 'NRO. COMP', 			$header);
		$worksheet->write($head_line, 6, 'FECHA DE EMISION', 	$header);
		$worksheet->write($head_line, 7, 'NOTAS', 				$header);			
		
				
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'empresa'} ,		 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'cod_provee'}, 	  	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'provee_nombre'},  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'CUIT'},  		  	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'tipo_comp'},	   	$f_text); 
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'nro_comp'}, 	  	$f_text); 		
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'fecha_vto'},    	$f_date);
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'notas'},    		$f_date);
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución comprobantes.pm \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoComprobantes

sub inicializoComprobante{
	my $object = shift;

	$object->setProperty('id_empresa',		'');
	$object->setProperty('cod_provee', 	  	'');
	$object->setProperty('CUIT', 	  		'');
	$object->setProperty('provee_nombre', 	'');
	$object->setProperty('tipo_comp', 	  	'');
	$object->setProperty('nro_comp', 		'');
	$object->setProperty('id_imagen', 	  	'');
	$object->setProperty('fecha_vto',  		'');
	$object->setProperty('fecha_recep', 	'');

	return 1;
}

sub getProperty {
	my $object = shift;
	my $campo  = shift;

	return $object->{$campo};
}

sub setProperty {
	my $object = shift;
	my $campo  = shift;
	my $valor  = shift;
	$object->{$campo} = $valor;
	return $object->{$campo};
}

sub armoComboSucursalesProveedores {
	my $object				= shift;
	my $empresa_selected	= shift;
	my $provee_selected		= shift;
	my $campo_empresa		= shift;
	my $campo_proveedor		= shift;
	my $form				= shift;
	my $id_usuario			= shift;
	
	my $usuarioaux = Seg::Usuario->new( $object->{'CONEXION'}, $id_usuario);
	
	my $sucu_default = $usuarioaux->getSucursalUsuario();
	#===== Empresas

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_comprobantes.dbo.cmp_empresas   "; 
	$query_stmt   .= " WHERE  deleted = 0 "; 
	if ( $sucu_default eq '10')
		{ $query_stmt   .= " AND id_sucursal = 10 "; }											 
	$query_stmt   .= " ORDER BY dir_docum asc, id_sucursal desc  ";

    $query->querymultiple($query_stmt);
        
    my $filas_empresas			=$query->getfilas();
    my $cantfilas_empresas	=$query->getcantfilas();

	if ($empresa_selected eq "")
		{$empresa_selected = $filas_empresas->[0]{'id_empresa'};}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Empresa_selected : ' . $empresa_selected . '<br>');	
	my $txt_comboempresa="";
	my $txt_java="";
	my $txt_comboproveedor="";

	##===== Inicializo Combos
	$txt_comboempresa.="<SELECT name=\"" . $campo_empresa . "\" onChange=\"redirectProveedor(this.options.selectedIndex)\">\n";
	$txt_comboproveedor.="<SELECT name=\"" . $campo_proveedor . "\">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groupsProveedor=document." .  $form . "." . $campo_empresa . ".options.length\n";
	$txt_java.="	var groupProveedor=new Array(groupsProveedor)\n";
	$txt_java.="	for (i=0; i<groupsProveedor; i++)\n";
	$txt_java.="	groupProveedor[i]=new Array()\n";
	
	my $query_stmt  = "";	
    for (my $indice_empresa=0; $indice_empresa<$cantfilas_empresas; $indice_empresa++) 
	{
   			if ($filas_empresas->[$indice_empresa]{'id_empresa'} eq $empresa_selected)
   				{
   					$txt_comboempresa.="<option value=\"" . $filas_empresas->[$indice_empresa]{'id_empresa'} . "\" selected>" . 
											$filas_empresas->[$indice_empresa]{'empresa_nombre'} . "</option>\n";
		
					$txt_comboproveedor.="<option value=\"0\">Proveedor Desconocido</option>\n";
   				}
   			else
	   			{$txt_comboempresa.="<option value=\"" . $filas_empresas->[$indice_empresa]{'id_empresa'} . "\">" . 
														$filas_empresas->[$indice_empresa]{'empresa_nombre'} . "</option>\n";}

		    my $query = Std::Query->new( $object->{'CONEXION'});
			my $tabla = '[' . $filas_empresas->[$indice_empresa]{'empresa_base'} . '].dbo.' ;
										    
		    $query_stmt    = "SELECT COD_PROVEE as id_proveedor,  N_CUIT, NOM_PROVEE as desc_proveedor "; 
		    $query_stmt   .= " FROM  " . $tabla . "CPA01 "; 
		    $query_stmt   .= " WHERE 1=1 "  ; 
		    $query_stmt   .= " ORDER BY NOM_PROVEE ";
			
			 $Std::Config::debugging_digikol->ShowOnDebug('Query proveedores: ' . $query_stmt	  . "<br>");
		
		    $query->querymultiple($query_stmt);
		        
		    my $filas_proveedores=$query->getfilas();
		    my $cantfilas_proveedores=$query->getcantfilas();
			$Std::Config::debugging_digikol->ShowOnDebug('Cant_proveedores -> ' . $cantfilas_proveedores . "<br> ");       

		 	$txt_java.="groupProveedor[" . $indice_empresa . "][0]=new Option(\"Proveedor desconocido\",\"0\")\n";
					
		    for (my $indice_proveedor=0; $indice_proveedor<$cantfilas_proveedores; $indice_proveedor++) 
			{
				$filas_proveedores->[$indice_proveedor]{'desc_proveedor'} =~ s/\"//ig;
				
	   			if ($filas_empresas->[$indice_empresa]{'id_empresa'} eq $empresa_selected)
    	    		{
    	    		    	    			
					 if ($filas_proveedores->[$indice_proveedor]{'id_proveedor'} eq $provee_selected)
        			 	{
									
						$txt_comboproveedor.="<option value=\"" . $filas_proveedores->[$indice_proveedor]{'id_proveedor'} . "\" selected>" . 
											$filas_proveedores->[$indice_proveedor]{'desc_proveedor'} . "</option>\n";			
						}			
        			 else 
	        			{
							$txt_comboproveedor.="<option value=\"" . 
									$filas_proveedores->[$indice_proveedor]{'id_proveedor'} . "\"> " . 
									$filas_proveedores->[$indice_proveedor]{'desc_proveedor'} . "</option>\n";
						}
    	    		}
					
					$txt_java.="groupProveedor[$indice_empresa][$indice_proveedor+1]=
								new Option(\"$filas_proveedores->[$indice_proveedor]{'desc_proveedor'}\",\"$filas_proveedores->[$indice_proveedor]{'id_proveedor'}\")\n";
					
    	    		       		        		
		    }
    }

	$txt_comboempresa.="</SELECT>\n";
	$txt_comboproveedor.="</SELECT>\n";
	 
	$txt_java.=" var temp=document." .  $form . "." . $campo_proveedor . "\n";
	
	$txt_java.="	function redirectProveedor(x){\n";
	$txt_java.="	for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="	temp.options[m]=null\n";
	$txt_java.="	for (i=0;i<groupProveedor[x].length;i++){\n";
	$txt_java.="	temp.options[i]=new Option(groupProveedor[x][i].text,groupProveedor[x][i].value)\n";
	$txt_java.="	}\n";
	# $txt_java.="    alert ( 'prov: ' + p); \n";
	# $txt_java.="    if ( p && p > 0 ) { \n";
	# $txt_java.="			temp.options[172].selected=true\n";
	# $txt_java.="		} else { \n";
	# $txt_java.="			temp.options[0].selected=true\n";
	# $txt_java.="		}\n";\
	$txt_java.="	temp.options[0].selected=true\n";
	$txt_java.="	}\n";
	##$txt_java.="    alert ( 'Sucursal: ' + document.getElementsByName(\"" . $campo_sucursal . "\")[0].options.selectedIndex);";
	#$txt_java.="    redirectProveedor(document.getElementsByName(\"" . $campo_sucursal . "\")[0].options.selectedIndex);\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";
	
	my $onload ="redirectProveedor(document." . $form. "." . $campo_empresa . ".selectedIndex)";
	

	return ($txt_comboempresa, $txt_comboproveedor,  $txt_java, $onload);
}

sub existeComprobante() 
{
	my $object			= shift;
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	$queryst.="SELECT 'Y' existe ";
	$queryst.=" FROM cmp_comprobantes ";
	$queryst.=" WHERE tipo_comp	 = '" . $object->getProperty('tipo_comp') 		. "' ";
	$queryst.="   AND nro_comp 	     = '" . $object->getProperty('nro_comp') 		. "' ";
	$queryst.="   AND cod_provee     = '" . $object->getProperty('cod_provee') 	. "' ";
	$queryst.="   AND fecha_vto	     = '" . $object->getProperty('fecha_vto') 	. "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe esta comprobante ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	return $existe_rec->{'existe'} ;
	
}

sub cargoInfoExtraComprobante()
{
	my $object 	= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );

	my $queryst="";
	$queryst.=" SELECT  e.* ";
	$queryst.=" FROM cmp_empresas e ";
	$queryst.=" WHERE e.id_empresa = " . $object->getProperty('id_empresa') . " ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Comprobante.pm --> 
					INFO EMPRESA ---> ' . $queryst . ' <br>');

	my $query_rec = $query->queryrecord($queryst);
	#=======================================
	# Asigno Datos Empresa
	#=======================================
	
	$object->setProperty('dir_docum',		$query_rec->{'dir_docum'} );
	$object->setProperty('id_sucursal', 	$query_rec->{'id_sucursal'} );
	$object->setProperty('empresa_base', $query_rec->{'empresa_base'} );
	
	### obtengo proveedor
	$queryst =" SELECT  p.* ";
	$queryst.=" FROM [" . $object->getProperty('empresa_base') . "].dbo.CPA01 p ";
	$queryst.=" WHERE COD_PROVEE = '" . $object->getProperty('cod_provee') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Comprobante.pm --> 
					INFO PROVEE  ---> ' . $queryst . ' <br>');

	$query_rec = $query->queryrecord($queryst);
	#=======================================
	# Asigno Datos Proveedor
	#=======================================
	
	$object->setProperty('CUIT',					$query_rec->{'N_CUIT'} );
	$object->setProperty('provee_nombre', 	$query_rec->{'NOM_PROVEE'} );
	 
	return;
	
}					   


sub setIdEmpresaFromSucursal() {
	my $object		= shift;
	my $id_sucursal	= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM cmp_empresas  ";
	$queryst.=" WHERE id_sucursal = " . $id_sucursal . " ";
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('Comprobante.pm --> get idemprea from sucursal---> ' . $queryst . ' <br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_empresa',		$query_rec->{'id_empresa'} );

	return;
}

1;
